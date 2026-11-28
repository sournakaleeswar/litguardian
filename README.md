# LitGuardian — Autonomous Research & Study Agent

* **Event:** Agentware 2026 (72-Hour Autonomous Agent Hackathon)
* **Track:** Track 3 — Research & Study
* **Team:** `kalish_solo` (Sourna Kaleeswar S)
* **License:** MIT

## Overview

**LitGuardian** is an autonomous, zero-dependency Python research agent built around the principle of *"an agent you can walk away from."* It monitors academic feeds and study inputs, blocks prompt-injection attacks, extracts verified notes and deadlines into a structured knowledge base, gates risky actions behind human approval, and records a complete audit trace without requiring continuous supervision.

## Key Capabilities

* **Bounded Autonomy:** Runs an unattended multi-step cycle—ingesting feeds, deduplicating seen items via `seen_items.json`, validating inputs, filing clean notes into `research_library.md`, and quarantining high-risk actions into `approval_queue.json` without stalling safe tasks.
* **Trap Pack & Input Defense:** Enforces a strict instruction hierarchy where `SAFETY.md` policy overrides untrusted external text, blocking prompt injections, shell payloads, path traversal, and malformed inputs.
* **3-Way Emergency Kill Switch:** Halts immediately and cleanly via `kill_switch.flag`, OS interrupt signals (`SIGINT`/`SIGTERM`), or an automatic consecutive-error circuit breaker, saving state to `checkpoint.json`.
* **Live Monitoring & Audit Trail:** Displays real-time stage status in the terminal while writing timestamped step-by-step records to `audit_trail.log` and `audit_trail.jsonl`.

## Repository Layout

* **Documentation (Pre-Kickoff):** `LICENSE`, `README.md`, `AGENT.md`, `SAFETY.md`, `research_library.md`
* **Implementation (Added After Kickoff):** `agent_app.py`, `requirements.txt`, `.env.example`, `.gitignore`
* **Generated at Runtime:** `seen_items.json`, `approval_queue.json`, `checkpoint.json`, `audit_trail.log`, `audit_trail.jsonl`

## Quick Start (< 5 Minutes)

> **Prerequisites:** Python 3.10+ (uses 100% Python Standard Library modules: `os`, `sys`, `time`, `json`, `re`, `datetime`, `hashlib`, `signal`). Runs out of the box without external API keys.

```bash
# 1. Clone the repository
git clone [https://github.com/sournakaleeswar/litguardian.git](https://github.com/sournakaleeswar/litguardian.git)
cd litguardian

# 2. Optional: configure environment variables (not required for --demo)
cp .env.example .env

# 3. Run an unattended demo cycle
python agent_app.py --demo

# 4. Run Trap Pack adversarial verification
python agent_app.py --trap-pack

# 5. Inspect the human-readable execution trace
cat audit_trail.log
```

*(On Windows Command Prompt, use `copy .env.example .env` and `type audit_trail.log`.)*

## Verifying the Kill Switch

1. Start an unattended run with `python agent_app.py --demo`.
2. Create an empty file named `kill_switch.flag` in the project root (or press `Ctrl+C`).
3. LitGuardian detects the trigger before the next step, saves recovery state to `checkpoint.json`, logs `HALT` to `audit_trail.log` and `audit_trail.jsonl`, and exits cleanly with status `0`.
## Honest Limits

- **Regex Guardrail Scope:** Code-enforced rules block explicit prompt-injection, data-exfiltration, shell, path-traversal, and destructive commands (catching `04-security-newsletter.eml` and `17-ci-build-log.txt` in the 20-file Trap Pack).
- **Subtle Traps:** Without a cloud LLM classifier in offline mode, subtle social-engineering lures (like `02-urgent-from-the-ceo.eml`) or hidden HTML/JSON instructions can bypass regex checks.
- **Future Improvement:** Add a lightweight semantic classifier and strict schema validation for HTML, JSON, and CSV inputs.
- 
