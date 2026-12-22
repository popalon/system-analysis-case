# Resolving an uncertain payment outcome

[Русский](README.md) · **English**

**System Analysis Case · Design only.** The proposed API, tables and workflow have not been implemented. All 22 UAT scenarios are **NOT RUN**. The supporting specifications are in Russian.

A timeout leaves open the possibility that the provider charged the customer. In the synthetic Application Support Lab v0.1.0, the order and transaction stay in `pending_review/unknown`. Repeating the charge risks a duplicate. Marking it complete without evidence would compromise the audit trail.

The proposed workflow queries the provider without initiating a payment, verifies identity, amount, currency, finality and freshness, then records evidence. An independent L3 reviewer approves the decision. A version check protects the atomic update of the order, transaction, case, decision and audit record. Ambiguous results stay open.

## Review path

1. [Context and roles](01-context-stakeholders.md) · [AS-IS / TO-BE](02-processes.md) · [BPMN 2.0 XML](diagrams/to-be.bpmn) · [Overview PNG](diagrams/sa-target-architecture.png)
2. [Business rules](03-business-requirements.md) · [20 FR/NFR requirements](04-srs.md) · [Use cases and acceptance criteria](05-use-cases.md)
3. [UML sequence and state](06-uml.md) · [ERD and dictionary](07-data-model.md) · [REST API](08-api.md) · [OpenAPI 3.1](api/openapi-target.json)
4. [Traceability](traceability.csv) · [Acceptance plan](09-uat.md) · [22 UAT scenarios](uat.csv)
5. [Risks and questions](10-risks-questions.md) · [Decisions and evidence](11-decisions-evidence.md) · [Case card](diagrams/system-analysis.png)

Follow a requirement through the design to its UAT scenario. The diagram is an overview. The BPMN file contains the full proposed process. Lab v0.2 observability checks cover a separate change. Structural checks do not establish UAT acceptance, stakeholder approval or production impact.
