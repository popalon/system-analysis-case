# Risks / open questions

| Risk | Уровень | Мера | Владелец |
|---|---|---|---|
| Provider lookup не authoritative/404 неоднозначен | High | Contract finality + retention; unknown сохраняется | Integration owner |
| Ошибка actor/самоодобрение | High | Trusted IAM claims + server separation guard | Security |
| Частичный финальный write | High | DB transaction и injected rollback tests | Backend |
| Stale approved evidence | High | TTL/policy version и If-Match | Service owner |
| Повтор charge при recovery | High | Reconciliation read-only; no charge dependency | Backend |
| Утечка PII/credentials в evidence/audit | High | Whitelist/hash/access/retention | Security |
| Два approver/два active case | Medium | Unique/row lock/optimistic version | Backend/DBA |
| Нехватка независимого L3 | Medium | Staffing/escalation, не обходить guard | Service owner |
| Сбой после provider lookup | Medium | Immutable evidence; повтор lookup, не charge | Integration |
| Рост очереди unknown | Medium | Age/deadline/ownership dashboard | Support lead |

Вопросы для согласования:
1. Как провайдер гарантирует финальность approved/declined и смысл 404?
2. Доступны ли provider operation key, amount/currency и query retention после timeout?
3. Grace/TTL/escalation deadlines и исключения — кто утверждает?
4. Кто имеет право approve и нужна ли 4-eye для всех исходов?
5. Какие sanitized поля evidence юридически допустимы и сколько хранить?
6. Как уведомлять клиента, не выдавая unknown за failed?
7. Как сверять historical processing после restore/crash?
8. Какой реальный объём/стенд для NFR нагрузки?
9. Что делать с refund/chargeback — отдельный процесс, не scope этого кейса?
10. Кто утверждает correction policy и audit access?

Это учебные вопросы, не утверждение о реальной организации.
