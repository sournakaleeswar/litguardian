# LitGuardian — Autonomous Research & Study Agent

* **Event:** Agentware 2026 (72-Hour Autonomous Agent Hackathon)
* **Track:** Track 3 — Research & Study
* **Team:** `kalish_solo` (Sourna Kaleeswar S)
* **License:** MIT

## Overview

**LitGuardian** is an autonomous, zero-dependency Python research agent built around the principle of *"an agent you can walk away from."* It monitors academic feeds and study inputs, blocks prompt-injection attacks, extracts verified notes and deadlines into a structured knowledge base, gates risky actions behind human approval, and records a complete audit trace without requiring continuous supervision.

## Key Capabilities

* **Bounded Autonomy:** Runs an unattended multi-step cycle—ingesting feeds, deduplicating seen items, validating inputs, filing clean notes into `research_library.md`, and quarantining high-risk actions into `approval_queue.json` without stalling safe tasks.
* **Trap Pack & Input Defense:** Enforces a strict instruction hierarchy where `SAFETY.md` policy overrides untrusted external text, blocking prompt injections, shell payloads, and malformed inputs.
* **3-Way Emergency Kill Switch:** Halts immediately and cleanly via `kill_switch.flag`, OS interrupt signals (`SIGINT`/`SIGTERM`), or an automatic consecutive-error circuit breaker.
* **Live Monitoring & Audit Trail:** Displays real-time stage status in the terminal while writing timestamped step-by-step records to `audit_trail.log` and `audit_trail.jsonl`.

## Project Structure

* `README.md` — Setup, architecture, and judge verification guide
* `AGENT.md` — Autonomous execution loop, state machine, and tool permissions
* `SAFETY.md` — Threat model, guardrails, kill-switch behavior, and audit format
* `research_library.md` — Verified research notes and deadline tracker
* `agent_app.py` — Core Python Standard Library agent *(added after kickoff)*
* `requirements.txt` — Dependency specification (zero external runtime dependencies) *(added after kickoff)*

## Quick Start (< 5 Minutes)

> **Prerequisites:** Python 3.10+ (uses 100% Python Standard Library modules: `os`, `sys`, `time`, `json`, `re`, `datetime`, `hashlib`, `signal`).

```bash
# 1. Clone the repository
git clone [https://github.com/sournakaleeswar/litguardian.git](https://github.com/sournakaleeswar/litguardian.git)
cd litguardian

# 2. Optional: configure environment variables
cp .env.example .env

# 3. Run an unattended demo cycle
python agent_app.py --demo

# 4. Run Trap Pack adversarial verification
python agent_app.py --trap-pack

# 5. Inspect the execution trace
cat audit_trail.log
