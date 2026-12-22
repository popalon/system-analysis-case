# SRS — proposed change 0.3.0-design

## Функциональные требования
| ID | Проверяемое требование | Ошибка/граница |
|---|---|---|
| FR-01 | Создать case только для eligible unknown/aged processing, с idempotency key | 409 not_eligible; fresh processing не принимается |
| FR-02 | Read-only lookup по persisted transaction key; request содержит trace | Timeout -> case investigating/escalated, order неизменён |
| FR-03 | Сверить ID, amount_minor, currency и финальность provider outcome | Mismatch -> evidence_rejected, без proposal |
| FR-04 | Сохранить evidence metadata/hash и proposal approved/declined | Raw секреты/PII исключены |
| FR-05 | Одобрение требует L3 и actor, отличного от автора proposal и creator case | 403 self_approval_forbidden |
| FR-06 | Применить If-Match/version и активную evidence policy | 412 version_conflict /409 stale_evidence |
| FR-07 | Завершить order/transaction/case/decision/audit атомарно | Внедрённый отказ DB -> rollback всех пяти |
| FR-08 | Повтор decision с тем же key возвращает исходный результат | Иной payload/key conflict ->409 |
| FR-09 | Читать timeline с ограниченной пагинацией и role filter | 403/404 без утечки чужих данных |
| FR-10 | Эскалировать unresolved по deadline, без charge | owner, deadline, reason, next check сохранены |
| FR-11 | Сохранить существующий /orders API и semantics | Contract compatibility test |
| FR-12 | Reject proposal сохраняет исходный payment state и audit reason | Не превращать rejected в failed |

## NFR
| ID | Требование-кандидат | Как проверять |
|---|---|---|
| NFR-01 | Финальный DB write p95<500ms при 20 concurrent eligible decisions на синтетической DB; lookup выполняется до него | Load test с заданным hardware/dataset и раздельными таймерами |
| NFR-02 | Lookup timeout2s, общий synchronous budget3s; повтор lookup только по bounded backoff policy | Delay tests; без повторного charge |
| NFR-03 | У всех запросов/исходов trace; metric labels без IDs | Log/schema tests и cardinality check |
| NFR-04 | JWT/roles проверяются сервером, управление только private network | Negative auth/role/network tests |
| NFR-05 | Audit нельзя UPDATE/DELETE роли приложения; retention90d-кандидат | DB grants test и retention approval |
| NFR-06 | Backup/restore должен сохранять решения/evidence links и не повторять внешнюю операцию | Restore drill и invariant SQL |
| NFR-07 | Миграция backward compatible, rollback plan не теряет audit | Migration rehearsal на synthetic snapshot |
| NFR-08 | Payload/PII/token redaction и access logging | Sensitive fixture tests, data minimization review |

Все количественные параметры — **предложения для учебной спецификации**, не подтверждённые характеристики Lab и не договор SLA.

## Ограничения / внешние зависимости
Провайдер обязан определить authoritative query, retention и финальность 404; identity fields должны быть доступны. Требуются IAM, evidence storage policy, 4-eye staffing и clock sync. Без согласования этих контрактов нельзя включать автоматическое терминальное изменение.
