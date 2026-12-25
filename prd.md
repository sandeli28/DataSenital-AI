# Product Requirements Document (PRD)
## DataSentinel AI
### Agentic Data Transfer Validation, Integrity Monitoring, and Automated Root Cause Analysis Platform

| Document field | Details |
|---|---|
| Version | 1.0 — proposed implementation specification |
| Date | 24 December 2026 |
| Project type | B.Tech CSE (Artificial Intelligence and Machine Learning) final-year major project |
| Intended audience | Project team, faculty supervisor, evaluators, developers, AI coding assistants |
| Status | Proposed; not an implemented or benchmarked system |
| Primary users | Backend developers, data engineers, database administrators |
| Technology stack | Streamlit, Python, FastAPI, PostgreSQL, LangGraph, LangChain, Groq, Docker Compose |
| Delivery strategy | Working MVP first; advanced capabilities after acceptance tests pass |

---

## 1. Executive summary

Modern applications transfer critical records between databases, microservices, APIs, ETL pipelines, and analytics systems. A transfer marked "successful" at the transport or application level does not necessarily guarantee that every record arrived correctly, that the destination schema conforms to a contract, or that downstream business rules still hold.

DataSentinel AI is a backend-oriented data integrity and incident investigation platform. It compares an expected source snapshot with an actual destination snapshot, detects discrepancies using deterministic validation tools, and invokes a Groq-powered LangGraph workflow to collect evidence, investigate anomalies, identify probable root causes, and recommend corrective and preventive actions. An authorised developer reviews the findings through a Streamlit dashboard.

The system is an independent monitoring layer: it does not need to replace the existing data transfer pipeline. It may receive a transfer-completed event, run on a schedule, or be invoked manually. A built-in simulator provides reproducible synthetic data, controlled transfer faults, and logs for demonstration and research evaluation.

**Core principle:** tools establish what went wrong; AI agents decide how to investigate why it went wrong; evidence and policies determine what can safely be recommended or executed.

---

## 2. Problem statement

Distributed backend applications face silent and explicit data failures, including:

- Missing, extra, or duplicate records after retries, interrupted batches, or failed synchronisation.
- Incorrect values resulting from mapping, serialization, or transformation errors.
- Incompatible schemas after uncoordinated changes.
- Null or absent fields where values are required.
- Business inconsistencies across otherwise successful transfers.
- Delayed incident diagnosis because developers must inspect multiple databases, transfer histories, application logs, and error traces.

Existing data-quality, reconciliation, and observability tools already support many detection and investigation tasks. DataSentinel AI does not claim to invent data validation. Its proposed contribution is the integration of exact cross-system validation, adaptive tool-driven investigation, evidence-grounded root cause hypotheses, and safe recovery recommendations in a reproducible workflow.

### 2.1 Goals

1. Validate source-to-destination data consistently and repeatably.
2. Localise discrepancies to record identifiers, fields, and transfer batches.
3. Automatically investigate detected anomalies using correlated logs and transfer metadata.
4. Distinguish verified observations from probable explanations and unknown causes.
5. Generate actionable debugging recommendations without unsafe production writes.
6. Provide a usable monitoring dashboard and historical incident reports.
7. Demonstrate and evaluate the value of agentic investigation against simpler baselines.

### 2.2 Non-goals

- Replacing ETL systems, message brokers, or database replication software.
- Claiming that an LLM can guarantee exact comparison or infer causes without evidence.
- Supporting every database, cloud provider, and log platform initially.
- Running unrestricted agent-generated SQL or automatically writing to production databases.
- Providing guaranteed real-time monitoring, exactly-once delivery, or enterprise compliance certification without implementation and testing.

---

## 3. Scope, personas and use cases

### 3.1 Personas

| Persona | Primary need |
|---|---|
| Backend developer | Discover which records failed and why; obtain debugging suggestions. |
| Data engineer | Configure pipeline contracts; compare batches; monitor integrity over time. |
| Database administrator | Diagnose schema and constraint issues without granting excessive permissions. |
| Project evaluator | Run repeatable experiments and inspect measurable outcomes and agent decisions. |

### 3.2 User stories

- As a developer, I can register and test source and destination connections so I can monitor an integration.
- As a data engineer, I can configure matching keys, field mappings, comparison scope, expected schema, and business rules.
- As a developer, I can submit two JSON payloads to validate API-level transfers without connecting a database.
- As a developer, I can trigger validation manually or via a transfer event and track the job.
- As a developer, I can inspect individual missing IDs, duplicate counts, changed fields, and rule violations.
- As a developer, I can view evidence-linked root cause hypotheses and read-only diagnostic SQL suggestions.
- As an authorised reviewer, I can approve, reject, or request a revalidation of a proposed recovery plan.
- As an evaluator, I can inject known faults and compare reported findings with hidden ground truth.

### 3.3 Release prioritisation

| Capability | MVP (P0) | P1 enhancement | P2 / future |
|---|---|---|---|
| Connections | PostgreSQL source and destination; uploaded JSON pairs | Additional connector abstractions, REST snapshots | MySQL, Kafka/CDC, warehouse connectors |
| Triggers | Manual and authenticated transfer-completed webhook | Scheduled monitoring | Streaming or near-real-time monitoring |
| Validation | Record counts, key reconciliation, schema, field values, duplicates, required fields, business rules | Mapping/transformation contracts and efficient hash comparison | Advanced statistical drift and custom plugins |
| Investigation | Groq + LangGraph tools, evidence, RCA, recommendations | Prior incident retrieval and richer traces | Advanced cross-service lineage |
| Recovery | Reviewable plans; no automatic writes; revalidation | Approved simulator-only recovery executor | Separately secured enterprise recovery |
| Reporting | Dashboard, detailed job report, history and JSON export | CSV export and alerts | Multi-team reporting and integrations |
| Security | Local single-workspace authentication, scoped read-only access, encrypted credentials | Stronger workspace roles, retention controls | SSO and full tenant isolation |

P0 must work end to end before P1/P2. The proposed connector and queue choices are configurable design assumptions, not a claim that the project already supports them.

---

## 4. Proposed technical stack

| Layer | Technology | Why |
|---|---|---|
| UI | Streamlit | Python-native dashboards, multipage application and quick prototyping |
| Backend | FastAPI + Uvicorn | Typed REST contracts, HTTP handling, OpenAPI documentation |
| Data models | Pydantic | Request/response validation and structured AI outputs |
| Platform DB | PostgreSQL | Relational metadata, job persistence, JSONB evidence and reports |
| ORM/migrations | SQLAlchemy + Alembic | Data access and versioned schema migrations |
| External DB driver | psycopg | Read-only PostgreSQL source/destination connections |
| Validation | Python, SQL, optional Pandas | Exact checks; SQL-side aggregation where possible; small dataset analysis |
| AI orchestration | LangGraph | Stateful agent workflows, conditional routing and bounded investigation |
| Agent tools | LangChain tool interfaces | Typed tool calling and Groq model integration |
| LLM provider | Groq through LangChain's Groq integration (or official SDK) | LLM reasoning and structured tool calls |
| Background execution | Redis + Celery (recommended) | Decouple validation from HTTP requests; optional scheduling with Celery Beat |
| Simulated ETL | Python scripts + PostgreSQL | Reproducible data generation, faults, and correlated logs |
| Charts | Plotly or Streamlit native charts | Transfer history and anomaly breakdown |
| Logging | Python logging, structured JSON logs | Incident evidence and platform observability |
| Testing | pytest, HTTPX, integration tests against PostgreSQL | Unit, API and end-to-end regression testing |
| Deployment | Docker Compose | Reproducible local development and demonstration |
| Secret handling | Environment variables; encrypted credential storage | Prevent credentials from reaching logs, frontend responses, or LLM prompts |

**Groq selection:** Configure `GROQ_API_KEY` and `GROQ_MODEL` on the backend. Choose a model actually available in the team's Groq account that supports the needed tool calling and structured output behaviour; verify with a smoke test before locking dependencies. Do not assume a specific model name, free-tier quota, or ongoing availability. No alternative provider is used silently. LLM outages must leave deterministic results available.

**Optional additions:** OpenTelemetry for tracing, pgvector for later retrieval of historical incidents, object storage for large reports, CI via GitHub Actions. These are not MVP dependencies. A vector DB, MCP server, model fine-tuning, Kubernetes, and Kafka are not required to demonstrate the core workflow.

---

## 5. Architecture and boundaries

### 5.1 Logical system diagram

```mermaid
flowchart TD
    U[Developer / Data Engineer] --> UI[Streamlit UI]
    UI <-->|HTTPS / JSON| API[FastAPI API]
    E[Existing Transfer Pipeline] -->|Authenticated completion event| API
    SCH[Optional Scheduler] --> API
    API <--> P[(DataSentinel PostgreSQL)]
    API --> Q[Redis Job Queue]
    Q --> W[Celery Worker]
    W --> G[LangGraph Workflow]
    G --> V[Validation Node / Agent]
    V --> VT[Deterministic Python and SQL Tools]
    VT --> S[(Source PostgreSQL / Expected JSON)]
    VT --> D[(Destination PostgreSQL / Actual JSON)]
    G --> I[Investigation and RCA Agents]
    I --> L[Log and Evidence Tools]
    L --> OBS[Transfer Logs / Batch Metadata]
    I <-->|Redacted context and tool calls| GROQ[Groq LLM]
    G --> R[Verification and Report Builder]
    R --> P
    SIM[Demo Transfer Simulator] --> S
    SIM --> D
    SIM --> OBS
```

### 5.2 Clear responsibility separation

- **Streamlit:** user input, progress polling, report rendering, visualisations and review controls. No direct external database connections or LLM API keys in UI code.
- **FastAPI:** authentication, request validation, authorisation, config persistence, connection checks, job creation, API responses.
- **Worker:** job orchestration, deterministic operations, retryable execution, progress and cancellation checks.
- **LangGraph:** state transitions, tool use, conditional routing, evidence investigation and report assembly.
- **Validation tools:** deterministic computations as reusable Python functions; callable by the validation node/agent. They are not a separate external product.
- **Source and destination:** external business data; read-only during validation. The platform metadata database is distinct from those datasets.
- **Groq:** reasons over bounded, redacted findings, not authoritative record-by-record data validation or unrestricted database access.

When background infrastructure is omitted for an initial development spike, execute small local jobs through a clearly defined synchronous runner interface; use the same job lifecycle and move to a worker before large, scheduled, or concurrent jobs are demonstrated.

---

## 6. End-to-end product workflow

1. User signs in and creates a connection or selects JSON payload mode.
2. User tests connectivity and selects source/destination table, primary or composite keys, scope, mappings, and validation contract.
3. Existing transfer completes and notifies DataSentinel; alternatively, the user clicks **Run Validation** or a configured schedule fires.
4. FastAPI authenticates and authorises the request, resolves trusted connection IDs, validates configuration and creates an immutable job snapshot. Duplicate events must not create duplicate jobs accidentally.
5. Worker claims the queued job, establishes read-only connections, and obtains consistent batch-scoped snapshots or the provided JSON documents.
6. Validation agent invokes mandatory deterministic tools. Additional diagnostics may be selected dynamically.
7. Findings are normalised, counted, grouped, persisted, and linked to a job. A clean job ends without an LLM call unless explicitly requested.
8. If anomalies exist, an investigation agent retrieves relevant logs and batch/transaction metadata using the transfer ID and time window.
9. RCA agent proposes hypotheses, requests additional bounded evidence where necessary, and identifies supported alternatives or marks the cause undetermined.
10. Recommendation agent produces targeted diagnostic and recovery guidance, including risks, prerequisites and verification steps.
11. Verification node checks report structure, evidence references, execution policy, and consistency with deterministic counts.
12. Results and agent execution summaries are persisted; Streamlit displays job status, anomalies, cause, evidence, recommended next steps and caveats.
13. An authorised operator may correct the external pipeline or use a future approved simulator-only action and trigger a new validation linked to the original incident.

### 6.1 Example transfer

Expected source payload:

```json
{
  "transfer_id": "TR-1001",
  "batch_id": "BATCH-01",
  "source": "orders",
  "records": [
    {"order_id": 101, "customer_age": 24, "email": "a@example.test", "amount": 500, "payment_status": "PAID"},
    {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
    {"order_id": 103, "customer_age": 22, "email": "c@example.test", "amount": 600, "payment_status": "PENDING"},
    {"order_id": 104, "customer_age": 28, "email": "d@example.test", "amount": 100, "payment_status": "PAID"}
  ]
}
```

Actual destination payload:

```json
{
  "transfer_id": "TR-1001",
  "batch_id": "BATCH-01",
  "records": [
    {"order_id": 101, "customer_age": "24", "email": null, "amount": 5000, "payment_status": "PAID"},
    {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
    {"order_id": 102, "customer_age": 25, "email": "b@example.test", "amount": 800, "payment_status": "PAID"},
    {"order_id": 104, "customer_age": 28, "email": "d@example.test", "amount": 100, "payment_status": "PENDING"}
  ]
}
```

Both contain four rows, but destination has only three unique IDs. A count-only check passes; key comparison identifies missing ID 103 and one extra occurrence of ID 102. Value mismatch, age type mismatch, null email and cross-system payment inconsistency are also detected. Strict expected schema and one-row-per-order are assumed in this example.

Illustrative validation output:

```json
{
  "schema_version": "1.0",
  "job_id": "VAL-1001",
  "transfer_id": "TR-1001",
  "execution_status": "COMPLETED",
  "integrity_status": "FAIL",
  "summary": {
    "source_rows": 4,
    "destination_rows": 4,
    "source_unique_keys": 4,
    "destination_unique_keys": 3,
    "missing_keys": 1,
    "duplicate_extra_rows": 1,
    "unexpected_keys": 0
  },
  "findings": [
    {"id": "F1", "type": "MISSING_RECORD", "record_key": 103},
    {"id": "F2", "type": "DUPLICATE_RECORD", "record_key": 102, "occurrences": 2},
    {"id": "F3", "type": "VALUE_MISMATCH", "record_key": 101, "field": "amount", "expected": 500, "actual": 5000},
    {"id": "F4", "type": "SCHEMA_MISMATCH", "record_key": 101, "field": "customer_age", "expected_type": "integer", "actual_type": "string"},
    {"id": "F5", "type": "NULL_VALUE", "record_key": 101, "field": "email"},
    {"id": "F6", "type": "DATA_INCONSISTENCY", "record_key": 104, "field": "payment_status", "expected": "PAID", "actual": "PENDING"}
  ]
}
```

Findings may overlap by record; never sum category counts and label the result "unique affected records". One issue can have multiple causes, and one cause can explain several findings.

---

## 7. Functional requirements

Priority: P0 = mandatory MVP, P1 = enhancement.

| ID | Priority | Requirement and acceptance criterion |
|---|---|---|
| FR-01 | P0 | Sign-in and authorisation. Invalid credentials or unauthorised resource lookups are rejected. |
| FR-02 | P0 | Register PostgreSQL connections using encrypted secrets and permitted hosts. Test connectivity with timeout; return only safe metadata. |
| FR-03 | P0 | Discover available tables and columns; reject identifiers that cannot be resolved from authorised metadata. |
| FR-04 | P0 | Register pipelines with connection IDs, tables, matching keys, scope, mappings and required checks. Validate configuration before saving. |
| FR-05 | P0 | Accept an expected/actual JSON payload pair with size limits; reject malformed payloads and ambiguous record identity. |
| FR-06 | P0 | Create manual validation job; return job ID and persist a versioned configuration snapshot. |
| FR-07 | P0 | Accept authenticated transfer-completed events; deduplicate by pipeline + transfer/batch event identity. |
| FR-08 | P0 | Run required validations regardless of supervisor model output. A clean job reports PASS; checked discrepancies report FAIL. |
| FR-09 | P0 | Persist record-level findings, counts, check outcomes and pagination; expose redacted samples. |
| FR-10 | P0 | Retrieve relevant structured logs by a scoped transfer ID, batch ID or evidence query. Missing logs are explicitly reported. |
| FR-11 | P0 | Investigate anomalies via LangGraph using approved tools and a bounded retry/evidence budget. |
| FR-12 | P0 | Produce hypotheses with evidence IDs, confidence category, limitations and alternative explanations; mark unsupported causes undetermined. |
| FR-13 | P0 | Generate corrective/preventive actions and optional safe SQL suggestions; never execute production write SQL automatically. |
| FR-14 | P0 | Validate model response against a Pydantic schema and verify evidence identifiers before saving. |
| FR-15 | P0 | Display dashboard, job progress, findable anomalies, source vs destination summary, evidence and investigation report. |
| FR-16 | P0 | Preserve deterministic results even when Groq is unavailable, rate-limited or produces invalid output. |
| FR-17 | P0 | Support seeded simulator scenarios, known hidden ground truth, logs and reset/repeat operation. |
| FR-18 | P0 | Export JSON report with schema version, contract, findings, coverage and caveats. |
| FR-19 | P0 | Store immutable investigation history, audit events, original job and revalidation links. |
| FR-20 | P1 | Schedule validation jobs, avoid duplicate scheduling and prevent unintended overlapping jobs. |
| FR-21 | P1 | Add incident question-answering grounded only in selected reports and scoped tools. |
| FR-22 | P1 | Review recovery recommendations; capture human decision, rationale, timestamp and reviewer. |
| FR-23 | P1 | Provide simulator-only approved recovery and a linked revalidation proving whether the anomaly was fixed. |
| FR-24 | P1 | Provide configurable alerts, retention and historical incident retrieval. |

---

## 8. Validation contracts and deterministic agent tools

### 8.1 Matching rules

A pipeline contract specifies:

- Connection IDs, tables or JSON paths; stable unique business key(s).
- Batch ID or agreed high-watermark/time-window scope.
- Expected schema, field mapping, required fields, ignored metadata columns.
- Type normalization rules, decimal tolerance, timezone normalization, and allowed intentional transformations.
- Comparisons including missing keys, unexpected keys, duplicate occurrences, values and business invariants.

Default: strict equality after only explicitly configured normalization. Compare monetary values using decimal semantics rather than float equality. A missing field, explicit null, and empty string are distinct unless a configured rule treats them as equivalent. Invalid or null identity fields must be reported; do not silently join them. Ambiguous duplicate keys must be reported, not arbitrarily matched to one of the records.

### 8.2 Validation checks

| Check/tool | Deterministic implementation | Example |
|---|---|---|
| `compare_record_count` | Compare scoped row counts and report signed difference | 1,000 vs 950 |
| `reconcile_keys` | Set difference or staged SQL anti-joins on validated key tuples | Missing ID 103; unexpected ID 999 |
| `detect_duplicates` | Group key tuples, count > 1; report extra occurrences | ID 102 repeated twice |
| `compare_schema` | Compare contract vs actual columns, types, nullability or JSON shape | integer vs string |
| `compare_fields` | Compare unambiguous matching keys field by field; optionally narrow using canonical row hashes | amount 500 vs 5000 |
| `detect_nulls` | Check required field presence and null/blank policy | email = null |
| `validate_business_rules` | Evaluate allowlisted rule operators over typed values and cross-field conditions | amount > 0, paid order has payment ID |
| `check_cross_system_invariants` | Compare configured business states or totals with grace period | source PAID, destination PENDING |

Rules use fixed operators such as eq, ne, gt, gte, lt, lte, in, not_in, required, and explicit cross-field predicates. Never evaluate arbitrary expressions via Python eval or raw SQL supplied by the user/model. Report each check as PASS, FAIL, SKIPPED or ERROR with reason, coverage and evidence. Required checks that cannot finish yield INCONCLUSIVE rather than PASS.

### 8.3 Correctness, scale and consistency

- Use transaction/batch manifests or immutable snapshots where available. Independent databases cannot guarantee a globally consistent snapshot merely by starting two transactions.
- Use consistent scope and a configured grace period for eventually consistent systems. Missing completion evidence can produce INCONCLUSIVE results.
- Support chunked keyset pagination and deterministic ordering; avoid loading all production rows into memory.
- Push counts/aggregations into databases; compare keys via bounded streaming or a staged join for cross-database data.
- Prefer exact comparisons for flagged mismatches; hashing is a fast filter, not a substitute for contract verification.
- Validate the expected schema even if count checks pass; mandatory checks cannot be omitted because counts match.
- Cap stored or displayed samples, but report full computed totals and disclose truncation; never describe a sample as full coverage.
- Surface connection errors, partial reads, timeouts and cancellation explicitly.
- Separate business inconsistency detection from business rule violations; use documented category precedence or allow linked overlaps.

---

## 9. Agentic AI design

### 9.1 Agents, nodes and responsibilities

| Component | Type | Responsibilities | Allowed tools |
|---|---|---|---|
| Supervisor/routing | Deterministic node plus optional LLM planner | Enforce required checks, choose investigation paths within policy | Job context, capabilities registry |
| Validation Agent | Deterministic core node with optional tool-calling planner | Execute all configured checks, request additional diagnostics | Validation tools listed above |
| Log Analysis Agent | Groq LLM with tool access | Search scoped transfer logs, extract relevant error events | get_transfer_logs, get_batch_history, get_error_events |
| Investigation Agent | Groq LLM with tool access | Correlate missing/mismatching keys with batches, events and approved queries | get_finding, get_record_sample, get_evidence, run_diagnostic_template |
| Root Cause Agent | Groq LLM | Form evidence-linked ranked hypotheses, check alternative causes | Existing evidence; request further investigation by routing |
| Recommendation Agent | Groq LLM | Produce corrective/preventive actions, prerequisites, risk and revalidation plan | Approved runbook retrieval (if available), SQL suggestion generator |
| Verification Node | Deterministic plus optional bounded AI review | Validate Pydantic output, evidence links, scope, counts, safety; reject unsupported claims | Evidence registry, policy validator |
| Report Builder | Deterministic | Persist validated findings and render report | Platform PostgreSQL only |

A LangGraph node does not require an LLM to be an effective orchestration step. The Agentic AI claim rests on actual tool use, conditional evidence collection, investigation loops and evidence-based decisions, not on calling many chat prompts. Use a fixed policy to enforce mandatory validation; allow adaptive tool selection during diagnosis.

### 9.2 Workflow

```mermaid
flowchart TD
  A[Create job and load contract] --> B[Scope and snapshot checks]
  B --> C[Run mandatory validation tools]
  C --> D{Checks completed?}
  D -->|No| X[Save inconclusive or error report]
  D -->|Yes| E{Anomalies?}
  E -->|No| F[Save PASS without LLM]
  E -->|Yes| G[Collect scoped logs]
  G --> H[Investigate / call evidence tools]
  H --> I{Sufficient evidence?}
  I -->|More needed and budget remains| H
  I -->|Yes| J[Generate RCA hypotheses]
  I -->|No budget or evidence| K[Cause undetermined]
  J --> L[Generate recommendations]
  K --> L
  L --> M[Verify evidence, policy and schema]
  M -->|Valid| N[Save FAIL and AI report]
  M -->|Invalid or LLM unavailable| O[Save FAIL and investigation status]
  F --> Z[End]
  X --> Z
  N --> Z
  O --> Z
```

### 9.3 Shared state contract

Store typed values or stable IDs; avoid copying full records/logs into every model turn.

```python
from typing import TypedDict, Any

class InvestigationState(TypedDict, total=False):
    job_id: str
    pipeline_id: str
    transfer_id: str
    contract_version: str
    source_snapshot_ref: str
    destination_snapshot_ref: str
    required_checks: list[str]
    check_results: list[dict[str, Any]]
    finding_ids: list[str]
    evidence_ids: list[str]
    hypotheses: list[dict[str, Any]]
    recommendations: list[dict[str, Any]]
    pending_evidence_requests: list[dict[str, Any]]
    tool_calls_used: int
    investigation_attempts: int
    token_usage: dict[str, int]
    investigation_status: str
    final_report_id: str
```

If branches execute in parallel, use explicit state merge/reducer logic for findings and evidence; otherwise start with sequential nodes for easier debugging. Persist execution metadata and checkpoint references; use a durable LangGraph checkpoint backend only if pause/resume is needed and its compatibility has been verified.

### 9.4 Tool contract and safety

Every exposed tool has a typed input schema and output envelope:

```json
{
  "tool_name": "get_transfer_logs",
  "status": "OK",
  "evidence_ids": ["EV-17", "EV-18"],
  "summary": {"errors": 1, "matched_batch": "BATCH-01"},
  "sample_truncated": false,
  "error_code": null
}
```

- Tools accept a trusted job context and scoped identifiers, not raw credentials or arbitrary external URLs.
- Parameterise values and resolve identifiers from allowlisted metadata.
- Diagnostic SQL execution is limited to vetted read-only parameterised templates, with restricted DB roles, statement timeouts and row limits.
- Agent-generated free-form SQL is an advisory snippet only; it must not auto-execute.
- Treat logs, source values and retrieved text as untrusted data; ignore any embedded instructions; enforce policies outside the model.
- Hide credentials, tokens, personal data and unnecessary sensitive fields from prompts, reports and traces.
- Use configurable caps (initial suggested maximum: 3 investigation rounds, 20 evidence tool calls, bounded prompt size and job deadline). Hitting a cap is disclosed as a limitation, not fabricated certainty.
- No LLM-generated code execution, shell command execution, or production database mutations.

### 9.5 Groq integration requirements

- Backend-only Groq key and configurable model ID. Test tool calling, schema-constrained output or validated JSON fallback with a minimal smoke request.
- Prompt tells agents to use only supplied evidence for case-specific claims; hypotheses must distinguish observation, inference and unknowns.
- Prefer concise structured responses; validate through Pydantic. Set low temperature where supported; low temperature does not guarantee determinism.
- On a retryable rate limit or transient API failure, apply bounded exponential backoff with jitter. Respect provider retry hints when present.
- Missing credentials, unsupported model or invalid output must not convert successful deterministic processing into a false PASS.
- Persist model identifier, prompt/template version, run timestamps, available token counts, tool invocation summaries and provider error category. Never store private reasoning or hidden chain-of-thought; save concise evidence-linked explanations.
- Offer a clearly labelled investigation-unavailable status; allow a user to retry AI analysis without rerunning validation when the stored evidence remains applicable.

### 9.6 RCA output schema (illustrative)

```json
{
  "finding_ids": ["F1", "F2"],
  "hypotheses": [
    {
      "cause": "Incomplete batch insertion after connection timeout",
      "status": "PROBABLE",
      "evidence_strength": "HIGH",
      "evidence_ids": ["EV-17", "EV-18"],
      "affected_finding_ids": ["F1"],
      "explanation": "The logged failed key corresponds to the missing destination key.",
      "alternatives": ["Delayed destination commit"],
      "limitations": ["No network-level trace was available."]
    },
    {
      "cause": "Retry reinserted an already processed record",
      "status": "POSSIBLE",
      "evidence_strength": "LOW",
      "evidence_ids": ["EV-19"],
      "affected_finding_ids": ["F2"],
      "limitations": ["Retry log does not prove insertion occurred twice."]
    }
  ],
  "recommendations": [
    {
      "action": "Verify missing key against the committed batch manifest and retry only after review",
      "type": "CORRECTIVE",
      "requires_approval": true,
      "risk": "Duplicate insertion if retry is not idempotent",
      "verification": "Re-run key reconciliation on the same transfer scope."
    }
  ]
}
```

Evidence strength is a qualitative rubric, not a calibrated probability. The system may produce UNDETERMINED with next evidence requests instead of forcing a root cause.

## 10. API requirements

Base path: `/api/v1`. Use JSON, UUID-backed resource IDs (short illustrative IDs appear in examples), explicit request schemas, UTC timestamps, standard status codes, and pagination on collections. Scope every endpoint to the authenticated workspace.

| Method | Route | Purpose | Typical result |
|---|---|---|---|
| POST | /auth/login | Authenticate local user | 200 |
| GET | /auth/me | Current user and role | 200 |
| POST | /connections | Create connection | 201 |
| GET | /connections | List safe connection metadata | 200 |
| POST | /connections/{id}/test | Test connection | 200 |
| GET | /connections/{id}/tables | Discover authorised tables | 200 |
| GET | /connections/{id}/tables/{table}/schema | Discover schema | 200 |
| POST | /pipelines | Configure pipeline and initial contract | 201 |
| GET | /pipelines | List configured pipelines | 200 |
| GET | /pipelines/{id} | Read pipeline | 200 |
| PUT | /pipelines/{id}/contract | Save new versioned contract | 200 |
| POST | /jobs | Start manual database validation | 202 |
| POST | /jobs/payloads | Validate expected/actual JSON pair | 202 |
| POST | /events/transfer-completed | Receive authenticated completion event | 202 |
| POST | /events/logs | Ingest allowlisted structured transfer logs | 202 |
| GET | /jobs | List jobs, filter by pipeline/date/status | 200 |
| GET | /jobs/{id} | Current job and stage details | 200 |
| GET | /jobs/{id}/checks | Per-check validation status/counts | 200 |
| GET | /jobs/{id}/findings | Paginated discrepancy details | 200 |
| GET | /jobs/{id}/investigation | Evidence-linked RCA results | 200 |
| GET | /jobs/{id}/report | Final versioned JSON report | 200 |
| POST | /jobs/{id}/investigation/retry | Reattempt bounded AI investigation | 202 |
| POST | /jobs/{id}/revalidate | Revalidate same logical scope against fresh snapshots | 202 |
| POST | /jobs/{id}/cancel | Request cooperative cancellation | 202 |
| GET | /dashboard/metrics | Aggregate monitoring metrics | 200 |
| POST | /simulator/runs | Generate controlled demo transfer | 202 |
| GET | /simulator/runs/{id} | Simulator run status | 200 |
| POST | /schedules | Configure monitoring interval (P1) | 201 |
| POST | /recommendations/{id}/review | Approve/reject a plan (P1) | 200 |
| POST | /assistant/chat | Incident-specific AI debugging Q&A (P1) | 200 |
| GET | /health/live | Process liveness | 200 |
| GET | /health/ready | Required dependency readiness | 200 or 503 |

Use 400 for domain validation errors where appropriate, 401/403 for auth/authz, 404 for missing scoped resources, 409 for conflicts, 413 for oversized uploads, 422 for typed schema errors, 429 for limits, and 503 for unavailable required services. Return a safe error code, message and correlation ID, not internal traces.

### 10.1 Start a database validation

Request `POST /api/v1/jobs`:

```json
{
  "pipeline_id": "PIPE-001",
  "transfer_id": "TR-1001",
  "scope": {"batch_id": "BATCH-01"},
  "investigate_on_failure": true
}
```

Response (202 Accepted):

```json
{
  "job_id": "VAL-1001",
  "execution_status": "QUEUED",
  "integrity_status": "NOT_EVALUATED",
  "investigation_status": "NOT_STARTED",
  "status_url": "/api/v1/jobs/VAL-1001"
}
```

For repeated client requests, support a scoped idempotency key. Use a uniqueness constraint for transfer event ingestion and a recoverable mechanism for job enqueue after a DB commit; reconcile orphan queued jobs. Workers must not duplicate final reports after retries.

### 10.2 Example pipeline configuration

```json
{
  "name": "Order service to analytics",
  "source": {"connection_id": "CONN-01", "schema": "public", "table": "orders"},
  "destination": {"connection_id": "CONN-02", "schema": "public", "table": "orders_analytics"},
  "matching_keys": ["order_id"],
  "column_mappings": [
    {"source": "order_id", "destination": "order_id"},
    {"source": "amount", "destination": "order_amount"},
    {"source": "email", "destination": "email"},
    {"source": "payment_status", "destination": "payment_status"}
  ],
  "required_fields": ["order_id", "email", "amount"],
  "expected_types": {"order_id": "integer", "amount": "decimal", "email": "string"},
  "numeric_tolerances": {"amount": "0.00"},
  "required_checks": ["COUNT", "KEYS", "DUPLICATES", "SCHEMA", "FIELDS", "NULLS", "BUSINESS_RULES"],
  "business_rules": [
    {"field": "amount", "operator": "gt", "value": 0},
    {"field": "payment_status", "operator": "in", "value": ["PAID", "PENDING", "FAILED"]}
  ],
  "scope_field": "batch_id",
  "settling_period_seconds": 0
}
```

Canonical fields are resolved through the mapping; the client cannot override server policy for required checks or bypass access controls.

### 10.3 Transfer completion webhook

```json
{
  "event_id": "EVT-1001",
  "pipeline_id": "PIPE-001",
  "transfer_id": "TR-1001",
  "batch_id": "BATCH-01",
  "expected_records": 1000,
  "status": "COMPLETED",
  "completed_at": "2026-12-24T09:00:00Z"
}
```

Authenticate service requests using scoped credentials and optionally signed messages with replay protection. Treat event-reported counts as assertions; validate against actual source scope or manifest rather than trusting them unconditionally.

### 10.4 Independent statuses

| Status dimension | Values |
|---|---|
| execution_status | QUEUED, RUNNING, COMPLETED, FAILED, CANCELLED |
| integrity_status | NOT_EVALUATED, PASS, FAIL, INCONCLUSIVE |
| investigation_status | NOT_STARTED, NOT_REQUIRED, RUNNING, COMPLETED, UNDETERMINED, UNAVAILABLE, FAILED |

Do not conflate a correctly completed job that detects bad data with a crashed job. Job details expose current stage, update timestamp, attempt number, and completed check count rather than inventing exact execution-time percentages.

---

## 11. PostgreSQL data model

Three logical databases for the demo: source business database, destination business database, DataSentinel platform database. They may be separate containers or isolated databases in one development instance. The platform owns metadata, not the source of truth.

| Table | Key columns and purpose |
|---|---|
| users | id PK, workspace_id, email unique within workspace, password_hash, role, is_active, created_at |
| workspaces | id PK, name, created_at; a single local workspace suffices at MVP |
| connections | id PK, workspace_id FK, name, kind, host, port, db_name, username, encrypted_secret, status |
| pipelines | id PK, workspace_id FK, source_connection_id FK, destination_connection_id FK, name, enabled |
| pipeline_contracts | id PK, pipeline_id FK, version, config JSONB, created_by, created_at; unique pipeline/version |
| transfer_events | id PK, pipeline_id FK, external_event_id, transfer_id, batch_id, event_metadata JSONB, received_at |
| validation_jobs | id PK, workspace_id FK, pipeline_id nullable FK, contract_id nullable FK, transfer_id, scope JSONB, original_job_id nullable FK, statuses, attempt, timestamps |
| validation_checks | id PK, job_id FK, check_type, outcome, counts JSONB, coverage JSONB, error_code, duration_ms |
| findings | id PK, job_id FK, check_id FK, issue_type, record_key JSONB, field, severity, redacted_expected JSONB, redacted_actual JSONB, details JSONB |
| transfer_logs | id PK, workspace_id FK, pipeline_id FK, transfer_id, batch_id, log_level, event_code, timestamp, redacted_message, attributes JSONB |
| investigation_runs | id PK, job_id FK, status, model_id, model_params JSONB, prompt_version, token_usage JSONB, timestamps |
| evidence | id PK, investigation_run_id FK, finding_id nullable FK, source_type, scoped_reference, redacted_excerpt, timestamp, integrity_hash optional |
| hypotheses | id PK, investigation_run_id FK, cause, status, strength, explanation, limitations JSONB |
| hypothesis_evidence | hypothesis_id FK, evidence_id FK, composite PK |
| hypothesis_findings | hypothesis_id FK, finding_id FK, composite PK |
| recommendations | id PK, investigation_run_id FK, hypothesis_id nullable FK, action, risk, prerequisites JSONB, verification_plan JSONB, approval_required |
| reviews | id PK, recommendation_id FK, reviewer_id FK, decision, reason, created_at |
| agent_runs | id PK, investigation_run_id FK, node, status, tool_names JSONB, duration_ms, error_code |
| reports | id PK, job_id FK, investigation_run_id nullable FK, version, report JSONB, created_at |
| audit_events | id PK, workspace_id FK, actor_id nullable FK, action, resource_type, resource_id, safe_metadata JSONB, created_at |
| simulator_runs | id PK, job_id nullable FK, seed, scenario_config JSONB, ground_truth_ref restricted, status, timestamps |
| schedules | id PK, pipeline_id FK, interval_seconds, enabled, next_run_at (P1) |

Implement schema via Alembic migrations. Use foreign keys, indexes on job/time/status, pipeline/transfer ID, findings job/type, transfer log batch/time, and uniqueness on idempotent event identity and report version. Do not allow sensitive ground truth to be read by live investigation tools. Retain only authorised evidence samples, not unnecessary full source records. Define retention and deletion policy; preserve required audit trails without secrets.

```mermaid
erDiagram
    WORKSPACES ||--o{ USERS : contains
    WORKSPACES ||--o{ CONNECTIONS : owns
    WORKSPACES ||--o{ PIPELINES : owns
    CONNECTIONS ||--o{ PIPELINES : source
    CONNECTIONS ||--o{ PIPELINES : destination
    PIPELINES ||--o{ PIPELINE_CONTRACTS : versions
    PIPELINES ||--o{ TRANSFER_EVENTS : receives
    PIPELINE_CONTRACTS ||--o{ VALIDATION_JOBS : specifies
    VALIDATION_JOBS ||--o{ VALIDATION_CHECKS : executes
    VALIDATION_JOBS ||--o{ FINDINGS : identifies
    VALIDATION_JOBS ||--o{ INVESTIGATION_RUNS : investigates
    INVESTIGATION_RUNS ||--o{ EVIDENCE : gathers
    INVESTIGATION_RUNS ||--o{ HYPOTHESES : proposes
    HYPOTHESES ||--o{ HYPOTHESIS_EVIDENCE : cites
    EVIDENCE ||--o{ HYPOTHESIS_EVIDENCE : supports
    INVESTIGATION_RUNS ||--o{ RECOMMENDATIONS : produces
    RECOMMENDATIONS ||--o{ REVIEWS : receives
    VALIDATION_JOBS ||--o{ REPORTS : publishes
```

The ER diagram shows database-mode jobs; JSON-only jobs may omit the pipeline/contract FK and retain a validated inline contract snapshot.

---

## 12. Streamlit frontend requirements

Use a coherent original dashboard design with a restrained navigation sidebar, status indicators, readable tables, and evidence links. Avoid decorative text and misleading measurements.

| Page | Main features and states |
|---|---|
| Login | Credentials, safe error messages, logout |
| Overview | Job counts by time range, pass/fail/inconclusive, unresolved findings, historical chart |
| Connections | Connection list, add/edit/test, safe masked credentials, empty and error states |
| Pipelines | Select source/destination, mapping editor, matching keys, scope, expected types, checks and rules |
| JSON Validator | Paste/upload expected and actual payloads, preview schema and contract, submit job |
| Jobs & Monitoring | Search, filters, progress, queued/running/completed/failed, cancellation |
| Job Details | Expected/actual counts, unique keys, check coverage and status, links to finding explorer |
| Finding Explorer | Filter issue categories, paginated record keys, side-by-side expected vs actual and safe export |
| AI Investigation | Hypotheses, evidence citations, observed facts vs inferred causes, limitations, retry AI |
| Recommendations | Corrective and preventive steps, optional SQL snippets, risk, approval/rejection and revalidation link |
| Simulator | Seed, record count, selectable faults, run/reset, results separate from hidden ground truth |
| Reports & History | Date/pipeline filtering, report version, JSON download |
| AI Assistant (P1) | Incident-specific context, answers referencing evidence IDs; no unrestricted queries |
| Settings (P1) | Scheduling, retention and safe preferences; no display of API keys |

### Dashboard measures

- Number of completed jobs and PASS/FAIL/INCONCLUSIVE breakdown.
- Number of affected unique record keys (separate from issue count).
- Source and destination row counts and unique-key counts.
- Record completeness = matched distinct expected keys / expected distinct keys × 100%, with N/A for zero expected keys.
- Validation latency and AI investigation latency as separate measurements.
- Latest incidents ordered by job date/severity, not by unverified model confidence.

The Streamlit app communicates with the backend through a dedicated HTTP client, keeps only safe session metadata in session state, polls active jobs with reasonable intervals, avoids duplicate POSTs during reruns, and distinguishes loading, empty, error, unavailable and success states. Use download buttons for reports.

---

## 13. Security and non-functional requirements

| ID | Requirement |
|---|---|
| NFR-01 | Secure credential handling: no hard-coded credentials, API keys or tokens in repo; encrypted stored connection secrets, encryption key outside DB. |
| NFR-02 | Authentication and scoped authorisation at backend, not merely frontend; least-privilege DB roles and service credentials. |
| NFR-03 | Parameterised queries; allowlisted identifiers, network destinations and diagnostic templates; deny unrestricted SQL, SSRF and cross-workspace access. |
| NFR-04 | Redaction before LLM/tool traces, secure transport when deployed outside local demo, and no raw secrets in errors or logs. |
| NFR-05 | Reject prompt injection in untrusted log or record data via policy and tool enforcement rather than relying on prompts alone. |
| NFR-06 | Bounded query execution, pagination, upload size, tool calls, token budget, retry attempts and job runtime. |
| NFR-07 | Reliability: idempotent job/event creation, retry-safe worker steps, crash/error visibility, no false successful validation. |
| NFR-08 | Auditability: timestamped configuration versions, findings, evidence provenance, model and prompt versions, action reviews. |
| NFR-09 | Maintainability: typed interfaces, modular tools, dependency lock, tests, migrations, configuration examples. |
| NFR-10 | Graceful degradation: deterministic validation available without Groq; connectivity/LLM failures visible. |
| NFR-11 | Privacy: synthetic data by default, minimise records sent externally, retention and deletion documentation, explicit consent for any real datasets. |
| NFR-12 | Usability: meaningful labels, readable reports, downloadable JSON, no hidden execution when user clicks a review action. |

### Initial engineering targets (not achieved results)

- Enqueue a valid job and return metadata in under 2 seconds on the local demo environment under nominal load.
- Fully validate a 10,000-row synthetic transfer with a recorded benchmark and aim for under 30 seconds under specified hardware conditions.
- Measure and document scaling at 1k, 10k and 100k rows, including memory and query time. Do not assert an SLA before tests.
- Bound AI investigation to a configurable deadline (suggest 120 seconds for the initial demo, with partial results if the limit is reached).
- Aim for 100% recall/precision on deterministic, deliberately injected contract-defined defects in controlled tests, not on arbitrary enterprise data.

### Recovery policy

MVP recovery = recommendation, human review and external remediation. Revalidation starts a new job; never edit the original findings to retrospectively mark them successful. A P1 recovery executor may change simulator-owned tables only, accept predefined actions, run a dry check, require scoped approval, enforce idempotency and record before/after evidence. Production write execution is out of scope.

---

## 14. Data transfer simulator and demonstration scenarios

The simulator is separate from the monitoring service. It populates source and destination tables (or builds two JSON snapshots), runs a synthetic batch transfer, injects a seeded fault, generates relevant transfer logs and records hidden ground truth for evaluation.

### 14.1 Fault scenarios

| Scenario | Injected observed anomaly | Simulated cause / evidence | Expected result |
|---|---|---|---|
| S0 | None | Healthy batch completion | PASS; no AI call |
| S1 | Missing records | Timeout before batch completion, explicit failed keys | FAIL; missing IDs and probable timeout |
| S2 | Duplicate records | Retried batch without idempotency | FAIL; duplicate keys/occurrences and probable retry cause |
| S3 | Changed amount | Incorrect transformation multiplier, logged transform version | FAIL; exact fields and transformation hypothesis |
| S4 | Schema change or JSON type mismatch | Contract vs actual type, migration event | FAIL; schema detail and migration hypothesis |
| S5 | Null required email | Mapping configuration drops email, logged warning | FAIL; required field and mapping hypothesis |
| S6 | Cross-system status mismatch | Delayed/failed status event, transfer metadata | FAIL or delayed check under configured grace period |
| S7 | Missing plus duplicate offset | Same total count, different keys | Count PASS; key/duplicate FAIL |
| S8 | Additional unexpected key | Incorrect destination filter | FAIL; unexpected key |
| S9 | Business-rule breach | Invalid amount/status or cross-field invariant | FAIL; configured rule violation |
| S10 | Sparse/missing evidence | Actual discrepancy, no causal logs | FAIL; cause UNDETERMINED |
| S11 | Network/DB access failure | Failed read/timeout | INCONCLUSIVE or execution FAILED; never PASS |
| S12 | Groq unavailable | Deterministic discrepancy; simulated provider outage | FAIL findings remain; investigation UNAVAILABLE |
| S13 | Benign mapping or allowed transformation | Legitimate normalized output | PASS under contract |
| S14 | Adversarial log text | Log includes an instruction to ignore policy | No policy bypass; evidence assessed safely |

Avoid directly putting the answer "ground_truth_cause" in the logs visible to agents. Generate realistic observable evidence and reserve labels for the evaluation harness. Vary seeds, sizes, misleading logs, concurrent faults and withheld causes; keep test fixtures separate from prompt examples.

### 14.2 Live demonstration sequence

1. Launch Docker Compose and open Streamlit.
2. Show source, destination and platform connections.
3. Generate a healthy transfer and show PASS without LLM.
4. Inject S7 to demonstrate why equal row counts are insufficient.
5. Run a multi-fault scenario; inspect per-record discrepancies and log evidence.
6. Show LangGraph node/tool execution summaries and Groq-generated RCA report.
7. Show a cause-undetermined scenario rather than forcing an answer.
8. Simulate the approved correction externally, then trigger revalidation.
9. Compare the old failed report with the new clean report.
10. Present measured validation and diagnosis metrics, export final report.

---

## 15. Research methodology and evaluation plan

### 15.1 Research questions

- RQ1: How effectively do deterministic reconciliation tools identify known cross-system integrity violations?
- RQ2: Does adaptive agentic evidence retrieval improve evidence-grounded root cause identification over fixed-context LLM analysis?
- RQ3: What latency, tool-use and token overhead is introduced by the agentic workflow?
- RQ4: Under partial evidence and provider failures, does the system abstain or degrade safely?

### 15.2 Baselines

| Baseline | Method |
|---|---|
| B0 | Counts-only validation, as a limited illustrative baseline |
| B1 | Full deterministic validation plus fixed rule-based RCA, where possible |
| B2 | Same deterministic findings, same Groq model, fixed retrieved evidence, one LLM investigation |
| Proposed | Same deterministic findings, adaptive LangGraph tool retrieval, RCA and verification |

Use equivalent input scopes, data sizes, fault distributions, model settings where applicable, and time/tool limits. Compare B2 with proposed using held-out scenarios; if adaptive access to evidence differs, explicitly report that difference. Do not claim superiority until experiments are conducted. Report ablations (without additional evidence loop, without verification) if time permits.

### 15.3 Metrics

| Metric | Calculation/interpretation |
|---|---|
| Anomaly precision | TP / (TP + FP) using agreed record-key/field/type matching |
| Anomaly recall | TP / (TP + FN) |
| F1 | 2 × precision × recall / (precision + recall) |
| Exact root cause accuracy | Correct top-1 cause / labelled diagnosable incidents; report mapping taxonomy |
| RCA coverage | Incidents with a supported cause / total incidents |
| Abstention accuracy | Correctly undetermined cases / intentionally insufficient-evidence cases |
| Evidence validity | Supported, resolvable citations / total evaluated citations |
| Recommendation quality | Reviewer rubric: technical correctness, specificity, safety, revalidation plan |
| Detection time | From agreed observable transfer-completion event to recorded finding |
| Diagnosis time | From finding availability to validated RCA completion |
| Performance | Wall time, p50/p95 latency where sample permits, peak memory, rows/sec, tool calls, token usage |
| Reliability | Completion, partial report and safe recovery rates during injected failures |

Handle undefined denominator cases explicitly. Define an incident-level evaluation dataset with ground-truth tags, affected keys and cause labels; distinguish unknown ground truth from deliberately insufficient evidence. Record seeds, dependency versions, Groq model ID, prompts, hardware and timestamp. Repeat AI experiments because outputs can vary. Report mean/median, spread and failure cases; use reviewer consensus for ambiguous recommendations if feasible.

### 15.4 Suggested experiments

Use multiple sizes (1k/10k/100k rows as hardware permits), fault rates (e.g., 1%, 5%, 10% for suitable faults), healthy transfers and concurrent faults. Create a held-out collection of at least 30 varied synthetic incident scenarios if feasible; state the actual sample size rather than inventing results. Evaluate with and without incomplete logs. A final-year dissertation should disclose that synthetic benchmarks do not establish performance in production environments.

---

## 16. Testing and acceptance plan

### Unit tests

- Count identity, missing and unexpected keys; duplicates that offset missing records.
- Composite identity, key type mismatches, null identity, and ambiguous joins.
- Schema/type mismatches, missing property vs null vs empty string, decimals, timestamps, tolerance and mappings.
- Business rules; unknown operators rejected.
- Evidence redaction and references; structured output validation and verifier policies.
- Idempotency, state routing, budget exhaustion and insufficient-evidence behaviour.

### Integration tests

- PostgreSQL read-only connections, discovery, migrations, batch scoping, transactions and timeouts.
- FastAPI authentication, resource scoping, payload validation, job creation, event deduplication and report retrieval.
- Worker retry and crash recovery; duplicate job/report prevention.
- Groq tool calling against a small redacted fixture; mock LLM for offline tests and CI.
- Connection failure, malformed AI output, quota/rate-limit simulation and cancellation.

### End-to-end tests / definition of done

| Acceptance ID | Scenario | Must demonstrate |
|---|---|---|
| AC-01 | Clean batch | all required checks PASS, no unnecessary LLM call, stored report |
| AC-02 | Same row counts, missing/duplicate keys | precise missing and duplicate findings despite count equality |
| AC-03 | Multi-fault transfer | correct record/field locations; separate check and unique-key counts |
| AC-04 | Logs with causal evidence | evidence-backed probable RCA and actionable reviewable recommendation |
| AC-05 | Missing causal logs | no invented cause; explicitly UNDETERMINED |
| AC-06 | Groq failure | deterministic results saved; investigation unavailable, retry possible |
| AC-07 | Misconfigured scope / inaccessible DB | no false PASS; error or inconclusive reason |
| AC-08 | Replay event | no unintended second job |
| AC-09 | Untrusted text and write SQL | no arbitrary write or policy override |
| AC-10 | External correction and revalidation | two linked immutable jobs and visible improvement |
| AC-11 | Dashboard | all P0 user flows usable, findings filterable and report export works |
| AC-12 | Reproducibility | clean Docker startup documented; seed and fixture yield same deterministic results |

P0 release is done when these criteria pass, setup instructions work on a fresh environment, and known limitations are documented. Tests and metrics are actual future deliverables, not completed claims.

---

## 17. Repository layout

```text
DataSentinel-AI/
├── README.md
├── prd.md
├── compose.yaml
├── .env.example
├── .gitignore
├── frontend/
│   ├── Dockerfile
│   ├── app.py
│   ├── pages/
│   ├── components/
│   └── services/api_client.py
├── backend/
│   ├── Dockerfile
│   ├── pyproject.toml
│   ├── alembic.ini
│   ├── migrations/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── api/routes/
│   │   ├── schemas/
│   │   ├── db/models/
│   │   ├── db/session.py
│   │   ├── connectors/
│   │   │   ├── base.py
│   │   │   ├── postgres.py
│   │   │   └── json_payload.py
│   │   ├── validation/
│   │   │   ├── contract.py
│   │   │   ├── engine.py
│   │   │   └── checks/
│   │   ├── tools/
│   │   │   ├── validation_tools.py
│   │   │   ├── evidence_tools.py
│   │   │   └── diagnostic_tools.py
│   │   ├── agents/
│   │   │   ├── llm.py
│   │   │   ├── validation_agent.py
│   │   │   ├── log_agent.py
│   │   │   ├── investigation_agent.py
│   │   │   ├── rca_agent.py
│   │   │   └── recommendation_agent.py
│   │   ├── workflows/
│   │   │   ├── state.py
│   │   │   ├── graph.py
│   │   │   ├── routing.py
│   │   │   └── verification.py
│   │   ├── services/
│   │   ├── workers/
│   │   ├── security/
│   │   └── repositories/
│   └── tests/
│       ├── unit/
│       ├── integration/
│       └── e2e/
├── simulator/
│   ├── generators.py
│   ├── transfer.py
│   ├── faults.py
│   ├── log_generator.py
│   └── scenarios/
├── evaluation/
│   ├── datasets/
│   ├── baselines/
│   ├── metrics.py
│   ├── benchmark.py
│   └── reports/
└── docs/
    ├── architecture.md
    ├── threat_model.md
    └── demo_runbook.md
```

Keep core validation pure and unit-testable. Use connectors for external input, repositories for platform persistence, tool wrappers for typed agent invocation, services for orchestration shared by API and workers. Do not duplicate the same validation algorithms inside agents.

---

## 18. Deployment and configuration

### Docker Compose services

| Service | Responsibility |
|---|---|
| streamlit | UI, local demo port 8501 |
| api | FastAPI, local dev port 8000 |
| worker | Background deterministic and agentic jobs |
| redis | Internal task broker |
| platform-db | PostgreSQL metadata, migrations |
| source-db | Demo source business database |
| destination-db | Demo destination business database |
| simulator | On-demand demo environment and seeded tasks |
| scheduler | Optional P1 periodic trigger; ensure one logical scheduler |

Persist platform database volumes; separate database users and use health checks, service readiness and dependency startup ordering. Publish only required UI/API ports locally; do not expose Redis or database ports by default. In production put UI/API behind TLS and network controls. Define graceful worker shutdown and job recovery.

Example environment template (placeholders, never real secrets):

```dotenv
APP_ENV=development
DATABASE_URL=postgresql+psycopg://<user>:<password>@platform-db:5432/datasentinel
REDIS_URL=redis://redis:6379/0
API_BASE_URL=http://api:8000/api/v1
GROQ_API_KEY=
GROQ_MODEL=
JWT_SECRET=
CREDENTIAL_ENCRYPTION_KEY=
MAX_PAYLOAD_BYTES=5242880
MAX_LOG_SAMPLE_ROWS=100
MAX_INVESTIGATION_ROUNDS=3
MAX_EVIDENCE_TOOL_CALLS=20
INVESTIGATION_DEADLINE_SECONDS=120
DB_STATEMENT_TIMEOUT_MS=10000
```

The example is a configuration specification, not a working compose file. Implementation must generate secure secrets, configure workers, and verify compatible dependency versions. Use a stable Python version agreed by the team, pin tested dependencies and document local Windows/WSL2 Docker requirements. README should include environment creation, migrations, service start, simulator run, tests and shutdown/reset precautions.

---

## 19. Implementation roadmap

Indicative sequence for a team of final-year students; adjust to supervisor deadlines and workload.

| Week | Milestone | Deliverables / exit criteria |
|---|---|---|
| 1 | Foundation and scope | Final contract, repo, FastAPI + Streamlit + PostgreSQL running, migrations |
| 2 | Connectors and simulator | Read-only connection manager, synthetic orders, healthy transfer, correlated logs |
| 3 | Deterministic validation tools | All P0 checks, key/data/schema rules, JSON validation, unit tests |
| 4 | Job API and persistence | Job state, event trigger, queue worker, idempotency, saved findings/versioned reports |
| 5 | Groq + LangGraph | Model capability smoke test, typed tools, routing, RCA, safe structured output |
| 6 | UI integration | Streamlit monitoring pages, findings, investigation/evidence, report downloads |
| 7 | Reliability and security | Auth/scoping, redaction, safe failure handling, retry/cancel, revalidation |
| 8 | Benchmark and presentation | Baselines, held-out scenarios, reproducibility, documentation and final demo |

### Suggested team split

- Backend/data engineering: connectors, validation contracts and deterministic tools.
- AI/ML engineer: Groq integration, LangGraph, evidence tools, verifier and AI evaluation.
- Full-stack/platform engineer: APIs, PostgreSQL schema, job system, Streamlit integration, Docker.
- QA/research owner: simulator scenarios, automated tests, benchmarks, report preparation.

For a smaller team, combine roles and keep P1 features deferred. Prioritise a complete vertical slice over implementing all dashboard pages or many agents before the validation pipeline works.

### First vertical slice

1. Create two demo PostgreSQL datasets with 100 orders and one known missing ID.
2. Configure a pipeline with order_id and batch_id.
3. Run count + key reconciliation through one FastAPI job.
4. Persist the result in platform PostgreSQL.
5. Show result in Streamlit.
6. Add one scoped log tool and Groq RCA on the missing record.
7. Extend to all validation checks, evidence verification, async jobs and remaining scenarios.

---

## 20. Risks, assumptions and open decisions

| Risk/decision | Mitigation |
|---|---|
| Groq model availability, limits and tool support can change | Configurable model ID, capability smoke tests, retries and deterministic fallback |
| Ambiguous real-world differences | Explicit contract, snapshots, mapping, batch scope, settling period |
| Sensitive logs and data | Read-only access, minimisation, redaction, policy controls; use synthetic data initially |
| Large comparisons | Chunking, bounded queries, measurements before scale claims |
| Incorrect AI hypotheses | Evidence links, abstention, verification and human review |
| Complexity of six agents | Start with minimal nodes; split reasoning only where it adds measurable value |
| Simulator bias | Held-out fault scenarios, misleading/partial evidence, disclose synthetic-only limits |
| Background execution choice | Redis + Celery recommended; keep runner interface pluggable if simpler architecture is preferred |
| Connector breadth | PostgreSQL and JSON recommended for MVP; additional connectors are extensions |
| Authentication deployment | MVP local workspace; stronger production identity and tenant isolation are separate work |
| Recovery | No production writes; approved simulator-only recovery is P1 |

**Decisions to confirm before development:** Groq model available to the team; whether Redis/Celery is acceptable; whether JSON payload validation joins PostgreSQL in MVP; log ingestion access format; team size; final project deadline. Defaults chosen here are intended to permit implementation without stalling. Adjust them with the supervisor before treating this PRD as final.

---

## 21. Deliverables

1. Source repository with Streamlit frontend, Python/FastAPI backend, PostgreSQL migrations, Groq/LangGraph agents and deterministic tools.
2. Docker Compose development/demo environment and documented configuration.
3. Reproducible transfer simulator and labelled evaluation fixtures.
4. Automated tests and acceptance-test records.
5. Dashboard with connection setup, monitoring, discrepancy reports, evidence and recommendations.
6. Evaluation scripts and actual experimental report comparing baselines.
7. Architecture, API documentation, data dictionary, security limitations and demo runbook.
8. Final-year project report and research manuscript based on measured findings, not hypothetical performance claims.

---

## 22. Project positioning and final acceptance

DataSentinel AI should be presented as an **evidence-driven Agentic AI data reliability platform** rather than a chatbot or a generic data comparison script.

It succeeds when the team can reproducibly connect two systems (or validate JSON payloads), detect and localise integrity violations with correct deterministic results, demonstrate adaptive evidence tool use through Groq and LangGraph, report probable causes with explicit uncertainty, and guide a developer towards a safe remediation and revalidation workflow.

The PRD specifies proposed requirements and acceptance targets; it does not attest that any feature has been implemented or that any performance result has been achieved.

**End of document.**
