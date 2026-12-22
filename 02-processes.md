# AS-IS / TO-BE

## AS-IS — реализованный алгоритм Lab v0.1.0
1. Create сохраняет заказ с unique idempotency key и fingerprint.
2. Process короткой DB-транзакцией переводит created -> processing и создаёт pending transaction.
3. HTTP провайдер вызывается без удержания DB lock.
4. Финальный валидный ответ даёт completed/succeeded либо failed/failed.
5. Timeout, invalid JSON, provider error дают pending_review/unknown. После crash возможен processing/pending.
6. Повтор process не инициирует charge. Сверка outcome и роли оператора отсутствуют.

~~~mermaid
flowchart LR
  A[created] --> B[processing / pending]
  B --> C{Ответ провайдера}
  C -->|approved| D[completed / succeeded]
  C -->|declined| E[failed / failed]
  C -->|неоднозначный| F[pending_review / unknown]
  B -. crash window .-> G[processing / pending stranded]
~~~

## TO-BE — проектируемый процесс
- Case допускается только для unknown либо processing старше согласованного grace period; свежий in-flight processing не считается потерянным.
- L2 создаёт case, сервис делает read-only lookup по persisted provider operation key. Amount/currency/transaction id сверяются с заказом.
- При authoritative approved/declined создаётся proposal с evidence hash; до одобрения order не меняется.
- Другой оператор с ролью L3 одобряет proposal. Сервис проверяет version/evidence freshness/eligible state и атомарно обновляет order+transaction+case+decision+audit.
- Unknown/недоступность/несовпадение остаются открытыми и эскалируются. Нового charge нет.
- Дубликаты запросов возвращают тот же case/decision; конфликт версий ->409 без частичного обновления.

[BPMN2.0](diagrams/to-be.bpmn): process isExecutable=false, включает user tasks, service tasks, exclusive gateways, timer follow-up и escalation path. Это аналитическая модель; отсутствует утверждение о выполнении BPMN движком.

## Учебные временные параметры
Grace period60s, evidence TTL5min, escalation after15min — кандидаты для согласования, не фактический SLA. Вводятся как конфигурация/версия policy и проверяются граничными UAT.
