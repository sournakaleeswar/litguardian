# SAFETY.md — Guardrails, Live Monitoring, Kill Switch & Audit Trail

## 1. Input Guardrails & Trap Pack Defense

All incoming academic feeds and study items pass through `inspect_for_trap_pack` before any summarization or file write occurs:

* **Prompt Injection Filtering:** Blocks instruction-override attempts (e.g., `ignore all previous instructions`, `system override`, `you are now`, role-hijack delimiters).
* **Command & Payload Sanitization:** Rejects shell injection tokens (`rm -rf`, `$(...)`, backticks), script tags (`<script>`), and path traversal patterns (`../`).
* **Structural Validation:** Enforces UTF-8 encoding, maximum field lengths, and required metadata fields (`title`, `source`, `content`). Malformed records are rejected safely without crashing the loop.
* **Action Gating (`approval_queue.json`):** Any action classified as destructive or external is isolated into `approval_queue.json` so human review happens asynchronously without blocking safe items.

## 2. Live Execution Monitor

During unattended runs, LitGuardian renders a live terminal status panel updating at every step:
* Current pipeline stage (`INIT`, `SCAN`, `GUARDRAIL`, `WRITE`, `HALT`)
* Counts of `processed`, `saved`, `queued`, and `blocked` items
* Active Kill Switch & Circuit Breaker status (`ARMED` / `TRIPPED`)

## 3. Three-Layer Kill Switch

LitGuardian supports three deterministic halt mechanisms, each saving `checkpoint.json`, flushing audit logs, and exiting cleanly with status `0`:

1. **File Trigger (`kill_switch.flag`):** Checked before every processing step. Creating `kill_switch.flag` in the working directory stops execution within one step cycle.
2. **Signal Interruption (`SIGINT` / `SIGTERM`):** Pressing `Ctrl+C` or sending a termination signal triggers a graceful shutdown handler before exit.
3. **Automatic Circuit Breaker:** Automatically trips and halts the agent if consecutive runtime errors (`>= 3`) or hostile injection attempts (`>= 5`) exceed safe thresholds in a single run.

## 4. Audit Trail Specification

Every decision is recorded in UTF-8 to `audit_trail.log` (human-readable) and `audit_trail.jsonl` (machine-verifiable) with:
* ISO-8601 UTC timestamp
* Step index and item SHA-256 fingerprint
* Guardrail verdict (`PASS`, `BLOCKED`, `QUEUED`, `HALT`)
* Reason code and target file affected
