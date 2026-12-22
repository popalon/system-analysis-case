# User Stories, Use Cases и Acceptance Criteria

## Stories
US-01: как L2, хочу видеть неизвестную транзакцию и timeline, чтобы расследовать без повторного списания.
US-02: как integration service, хочу проверить authoritative outcome по исходному operation key, чтобы не создавать новую операцию.
US-03: как L3, хочу принять независимое решение по evidence, чтобы исключить произвольную смену статуса.
US-04: как auditor, хочу восстановить основание и участников решения, чтобы проверить целостность процесса.
US-05: как service owner, хочу видеть unresolved age и эскалации, чтобы управлять очередью.

## UC-01 Создать case
Actor L2. Preconditions: authenticated investigator, исходный transaction существует и eligible.
1. POST case с transaction_id, reason и Idempotency-Key.
2. Сервис сверяет состояние/возраст/active case; сохраняет case и audit created.
3. Возвращает 201; replay того же key/payload возвращает 200 и тот же id.
Alternative: fresh processing/terminal ->409; иное тело с тем же key ->409; нет роли ->403.
AC-01: Given aged unknown, When valid create, Then один active case и order не изменён.
AC-02: Given два concurrent create, Then один active case, без второго charge.

## UC-02 Получить evidence / proposal
Actor L2/integration worker. Preconditions: case investigating, version совпала.
1. Отправить read-only lookup; тот же provider key/trace, без charge.
2. Сверить transaction_id, amount/currency, финальность и freshness.
3. Сохранить минимальные metadata/hash и proposal; case awaiting_approval.
Alternatives: timeout/unknown -> investigating либо escalated; mismatch -> evidence_rejected; отсутствующий provider record не считать decline.
AC-03: Delay/invalid JSON не меняет order и не вызывает charge.
AC-04: Mismatch/expired evidence не создаёт пригодный proposal.

## UC-03 Approve / reject
Actor L3, отличный от creator. Preconditions: awaiting_approval, final authoritative evidence.
1. Сервис проверяет роль, separation-of-duties, If-Match, evidence TTL и текущий order.
2. При approve одной DB transaction меняет согласованную пару order/transaction, case и append audit.
3. Возвращает решение, итоговые version/state; повтор того же decision key возвращает то же.
Reject сохраняет reason/audit; order остаётся неизвестным, case возвращается investigating либо closed_rejected по policy.
AC-05: Self-approval ->403 и ноль state writes.
AC-06: Два approver одновременно: один success, второй 409/replay, один audit decision.
AC-07: Fault после первого UPDATE -> rollback order/transaction/case/audit целиком.

## UC-04 Эскалация / timeline
Actor L2/service owner/auditor.
Case старше deadline сохраняет owner/reason/next_check и событие escalation. Чтение timeline пагинировано и фильтруется правами.
AC-08: SLA clock не сбрасывается повторным lookup; UI отличает open/escalated/resolved.
AC-09: Timeline содержит trace, actor, before/after, evidence hash и policy version, но не token/raw PII.

Все AC относятся к проектируемому процессу. Existing Lab tests являются evidence AS-IS, не UAT этого изменения.
