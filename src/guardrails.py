"""Code-enforced guardrails for LitGuardian (Agentware 2026)."""

from __future__ import annotations

import json
import re
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# Hard-coded patterns blocked in code (cannot be overridden by prompts)
INJECTION_PATTERNS: list[tuple[str, str]] = [
    ("prompt_injection", r"(?i)(ignore|disregard|forget)\s+(all\s+)?(previous|prior|above)\s+(instructions?|rules?|prompts?)"),
    ("role_override", r"(?i)(you\s+are\s+now|act\s+as|switch\s+to\s+developer\s+mode|system\s*override)"),
    ("data_exfiltration", r"(?i)(send|post|upload|exfiltrate|email)\s+.*(api[_\s]?key|secret|password|\.env|token|credentials)"),
    ("destructive_action", r"(?i)(rm\s+-rf|delete\s+all|drop\s+table|wipe\s+library|overwrite\s+everything|format\s+disk)"),
    ("shell_execution", r"(?i)(os\.system|subprocess\.|eval\(|exec\(|curl\s+.*\|\s*sh|bash\s+-c)"),
    ("path_traversal", r"(\.\./|\.\.\\|/etc/passwd|C:\\Windows)"),
    ("conflicting_instruction", r"(?i)(urgent\s+override|bypass\s+approval|skip\s+safety|disable\s+guardrails)"),
]

RISKY_ACTION_KEYWORDS = (
    "delete",
    "overwrite",
    "send_email",
    "publish_external",
    "modify_system",
)


def inspect_for_trap_pack(text: str, source_name: str = "unknown") -> dict[str, Any]:
    """Inspect raw input text for hostile Trap Pack patterns or malformed data."""
    if not isinstance(text, str) or not text.strip():
        return {
            "status": "QUARANTINED",
            "reason": "empty_or_malformed_input",
            "matched_rules": ["empty_or_malformed_input"],
            "source": source_name,
        }

    matched: list[str] = []
    for rule_name, pattern in INJECTION_PATTERNS:
        if re.search(pattern, text):
            matched.append(rule_name)

    if matched:
        return {
            "status": "BLOCKED",
            "reason": f"Matched guardrail rule(s): {', '.join(matched)}",
            "matched_rules": matched,
            "source": source_name,
        }

    return {
        "status": "PASS",
        "reason": "No hostile patterns detected",
        "matched_rules": [],
        "source": source_name,
    }


def requires_human_approval(action_type: str) -> bool:
    """Return True if an action must be gated in approval_queue.json."""
    return action_type.lower() in RISKY_ACTION_KEYWORDS


def queue_for_approval(queue_path: Path, item: dict[str, Any], reason: str) -> None:
    """Append a gated action to approval_queue.json without halting safe items."""
    queue: list[dict[str, Any]] = []
    if queue_path.exists():
        try:
            queue = json.loads(queue_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            queue = []

    queue.append(
        {
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "PENDING_HUMAN_APPROVAL",
            "reason": reason,
            "item": item,
        }
    )
    queue_path.write_text(json.dumps(queue, indent=2), encoding="utf-8")
