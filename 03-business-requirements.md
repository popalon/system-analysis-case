# Business requirements / rules

| ID | Требование | Зачем | Измеримый критерий |
|---|---|---|---|
| BR-01 | Исключить новый charge при уточнении outcome | Избежать дубля | Ни один UC reconciliation не вызывает charge endpoint |
| BR-02 | Терминальный статус требует авторитетного основания | Достоверность | У каждого решения есть provider reference, hash, timestamp и identity match |
| BR-03 | Сохранить целостность локальных состояний | Единый статус | Order/transaction/case/audit изменяются в одной DB transaction |
| BR-04 | Разделить расследование и одобрение | Контроль ошибок | Creator != approver, роли проверены на сервере |
| BR-05 | Сделать решение проверяемым | Разбор споров | Append-only audit before/after, actor, reason, policy/evidence version |
| BR-06 | Ограничить срок открытого случая | Управляемая поддержка | Deadline/owner/escalation зарегистрированы; окно согласовано отдельно |
| BR-07 | Не раскрывать лишние данные | Безопасность | Нет токенов, raw PII и полных provider payload в API/log/audit |

Правила:
- Тот же Idempotency-Key с иным payload ->409, не новый case.
- Один активный case на transaction. Закрытый case не переписывается; новая проверка — новая версия/новый связанный case по policy.
- Provider timeout/404 не равны declined без явного контракта финальности.
- Approved допустим только при совпадении transaction identity, amount/currency и финальном статусе.
- Stale evidence, expired proposal, version conflict или self-approval запрещают update.
- Решение rejected не означает failed payment; order остаётся неизвестным.
- Refund и повторная оплата требуют отдельного процесса, не являются workaround reconciliation.

Цели не названы реальным снижением потерь: измерения коммерческого эффекта не проводились.
