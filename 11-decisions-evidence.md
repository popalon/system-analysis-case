# Decisions and evidence boundaries

ADR-01: Query outcome without retry charge. Причина — неоднозначность timeout; альтернатива автоматического повторного списания отвергнута.
ADR-02: Separate case states from order states. Позволяет расследовать без недостоверного terminal state.
ADR-03: Independent approval + atomic local commit. Альтернатива ручному SQL status edit не даёт контролируемого audit.
ADR-04: Evidence metadata/hash rather than raw provider body. Минимизирует данные; требует согласованного canonical representation.
ADR-05: Version + unique constraints + DB transaction. Клиентский If-Match сам по себе не предотвращает два active case.
ADR-06: Target spec kept separate from implemented Lab API. Документация не является доказательством работающего reconciliation.

AS-IS evidence: source files Lab и отчёты итераций 1.3/1.4. Runtime results относятся только к фактически выполненным CI сценариям. TO-BE UAT NOT RUN. BPMN/ERD/OpenAPI — проектные артефакты, не исполняющийся production workflow.
