# UAT plan

[Исполнимый как таблица набор сценариев](uat.csv), [traceability](traceability.csv).
Среда будущей UAT: отдельная synthetic DB, управляемый provider query mock, два distinct actors L2/L3 и третий auditor, синхронизированные часы. Не использовать реальные customer/payment данные.
Entry criteria: согласованный provider contract/policy, реализованные target API/schema/IAM, миграция и обратная совместимость зелёные.
Exit: все critical UAT PASS с evidence, нет открытых integrity/security defects; performance отдельно измерена на заявленном стенде.
Статус всех target UAT: NOT RUN — функциональность ещё проектируется. Нельзя переносить 20 unit passes ядра в UAT reconciliation.

На каждый run фиксировать commit, scenario id, pre-state, actor/role, request/trace, provider observation, DB/audit after, measured latency и verdict. В отказных сценариях доказать отсутствие charge и отсутствие частичного state write.
