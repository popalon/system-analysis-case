# UML Sequence / State — TO-BE

~~~mermaid
sequenceDiagram
  actor L2 as Investigator L2
  participant R as Reconciliation API
  participant P as Provider query
  participant D as PostgreSQL
  actor L3 as Independent approver
  L2->>R: create case + idempotency key
  R->>D: eligibility + unique active case + audit
  L2->>R: refresh evidence + If-Match
  R->>P: GET outcome (same operation key)
  P-->>R: final status + identity + timestamp
  R->>R: verify identity, amount/currency, freshness
  R->>D: evidence metadata + proposal + audit
  L3->>R: approve proposal + If-Match + decision key
  R->>R: role and creator != approver
  R->>D: BEGIN / compare version and eligible state
  R->>D: update order + transaction + case + append audit
  R->>D: COMMIT
  R-->>L3: decision + final versions
  Note over R,P: No charge or refund call exists in this flow
~~~

~~~mermaid
stateDiagram-v2
  [*] --> investigating: eligible case created
  investigating --> awaiting_approval: verified final evidence
  investigating --> escalated: unknown or deadline
  escalated --> investigating: authorized follow-up
  awaiting_approval --> resolved: independent approve + atomic commit
  awaiting_approval --> investigating: reject / stale evidence
  awaiting_approval --> awaiting_approval: version conflict, no write
  resolved --> [*]
~~~

Состояния case не добавляются в orders.status. До final approval order сохраняет pending_review/aged processing. На уровне order TO-BE добавляет только охраняемый переход в completed/failed; все остальные действующие переходы сохраняются.
