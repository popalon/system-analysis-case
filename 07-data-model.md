# ERD / data dictionary

## AS-IS
orders и transactions реализованы в Lab db/001_schema.sql, связь 1:0..1, деньги integer minor units, UTC timestamptz; исходный request fingerprint и unique idempotency key.

## TO-BE additions — не мигрированы
~~~mermaid
erDiagram
  ORDERS ||--o| TRANSACTIONS : has_one
  TRANSACTIONS ||--o{ RECONCILIATION_CASES : investigated_by
  RECONCILIATION_CASES ||--o{ PROVIDER_EVIDENCE : contains
  RECONCILIATION_CASES ||--o{ RECONCILIATION_DECISIONS : proposes
  RECONCILIATION_CASES ||--o{ CASE_AUDIT : records
  PROVIDER_EVIDENCE ||--o{ RECONCILIATION_DECISIONS : grounds
~~~

| Entity.field | Тип/обязательность | Смысл / constraint |
|---|---|---|
| cases.id | uuid PK | Внутренний case id |
| cases.transaction_id | FK NOT NULL | Исходная операция; partial UNIQUE для active cases |
| cases.state | enum NOT NULL | investigating/awaiting_approval/escalated/resolved |
| cases.creator_actor_id | opaque id NOT NULL | Actor из проверенных auth claims, не тела запроса |
| cases.owner_role | enum NOT NULL | Владелец очереди |
| cases.reason | bounded text NOT NULL | Причина без PII/секретов |
| cases.version | bigint NOT NULL | Optimistic concurrency, increment on write |
| cases.deadline_at | timestamptz | Policy-derived deadline, не переносится replay |
| cases.idempotency_key/request_hash | unique key/hash | Дедупликация create |
| evidence.id | uuid PK | Неизменяемое основание |
| evidence.case_id | uuid FK NOT NULL | Владелец evidence; ON DELETE RESTRICT |
| evidence.policy_version | bounded string NOT NULL | Версия проверок финальности/TTL |
| evidence.provider_operation_key | bounded id | Ключ исходной transaction, не новый charge |
| evidence.outcome | enum | approved/declined/unknown |
| evidence.amount_minor/currency | bigint/char3 | Проверка идентичности суммы |
| evidence.observed_at/expires_at | timestamptz | UTC и policy TTL |
| evidence.payload_sha256 | char64 | Hash sanitized canonical evidence |
| evidence.source_ref | bounded opaque ref | Без токена или credentials URL |
| decisions.id | uuid PK | Decision id и unique decision key |
| decisions.case_id | uuid FK NOT NULL | Решение принадлежит этому case |
| decisions.evidence_id | FK NOT NULL | Основание proposal; evidence.case_id должен совпадать |
| decisions.creator_actor_id | opaque id NOT NULL | Автор proposal из auth claims |
| decisions.idempotency_key/request_hash | scoped unique/hash | UNIQUE(case_id, key), конфликт изменённого payload |
| decisions.approver_actor_id | opaque id | Отличается от creator proposal и case creator |
| decisions.outcome | enum NOT NULL | proposed terminal outcome: approved/declined |
| decisions.status | enum NOT NULL | proposed/approved/rejected |
| decisions.created_at/decided_at | timestamptz NOT NULL / nullable | UTC, decided_at только после решения |
| cases.created_at/updated_at | timestamptz NOT NULL | UTC, обновление при переходе |
| audit.created_at | timestamptz NOT NULL | Серверное время события |
| audit.id/case_id | uuid/FK | Append-only событие |
| audit.event/actor/trace/policy_version | bounded fields | Достоверный контекст |
| audit.before/after | sanitized JSON | Только минимальные статусы/versions |

Инварианты: один active case на transaction; evidence и неизменяемые поля proposal immutable; decision status меняется однократно из proposed в approved/rejected; transition update и audit в одной транзакции; currency/amount совпадают; повторный decision key не даёт нового write.
Миграция: добавить таблицы и version columns с defaults; deploy read path; включить writes feature flag после UAT. Rollback отключает feature flag и новые writes, сохраняет audit/evidence; DROP и потеря истории не допускаются.

Проверка ролей использует серверный actor, а не поля клиента. Case creator и proposal creator должны быть сохранены явно, даже если в данном UC это один L2. В approval запрещено совпадение с обоими. Version guard относится к cases.version; перед commit под row lock повторно проверяются текущие order/transaction states и совпадение evidence. Отдельная version для order не заявлена как уже реализованная.

Proposal имеет неизменяемые creator/evidence/outcome; однократно фиксируемые approver/status/decided_at входят в ту же DB-транзакцию, что и order/transaction/case/audit. Повторный approve возвращает сохранённый результат, не создавая вторую запись перехода. Откат включает также decision status.
