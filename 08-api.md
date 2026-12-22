# Target REST API

[OpenAPI3.1 target](api/openapi-target.json), version0.3.0-design. Это проектируемый контракт; соответствующих маршрутов в текущем Lab нет. Реальный AS-IS OpenAPI сохраняется отдельно в runtime evidence.

| Method/path | Роль | Семантика |
|---|---|---|
| POST /reconciliation-cases | L2 investigate | eligible transaction, reason, Idempotency-Key;201/200 replay |
| GET /reconciliation-cases/{case_id} | L2/L3/audit | case/version/evidence refs; ETag |
| POST /reconciliation-cases/{case_id}/evidence-refresh | L2 investigate | read-only provider lookup, If-Match;200 verified либо 202 unresolved |
| POST /reconciliation-cases/{case_id}/decisions | L3 approve | decision key, proposal_id, evidence_id, approve/reject, reason, If-Match |
| GET /reconciliation-cases/{case_id}/timeline | L2/L3/audit | cursor pagination, max100 |

Provider query: GET /payments/{provider_operation_key}; response identity/outcome/reference/observed_at. Обязательство финальности/retention404 нужно согласовать с провайдером.

Common errors:401 invalid identity;403 role/self-approval;404 inaccessible/missing;409 idempotency/state/evidence conflict;412 If-Match precondition failed;422 invalid body;502 invalid provider response;503 unavailable dependency;504 lookup timeout. Ошибки содержат code+correlation_id, без raw backend message.
Сервис берёт actor/role из доверенных claims. Client-supplied actor_id не используется. Optimistic ETag не заменяет DB row/unique guards.

Пример: unknown transaction -> create case -> evidence refresh approved -> independent decision approve. До последнего atomic commit order не становится completed.

Strong ETag задаётся как quoted case version (например, "3"); несовпадение If-Match возвращает412. При replay сначала проверяются auth/role/separation и сохранённый idempotency result; корректный повтор возвращает исходный результат, даже если его исходный ETag уже старый. При новом решении proposal/evidence должны принадлежать этому case и совпадать с активным proposal; actor из тела не принимается. Schema успешных ответов и error envelope связаны с components, timeline ограничен100 items.
