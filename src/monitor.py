"""Live monitor, 3-way Kill Switch, and JSONL audit trail for LitGuardian."""

from __future__ import annotations

import json
import os
import signal
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


class KillSwitchTriggered(Exception):
    """Raised immediately when any of the 3 kill switches activates."""


class AgentMonitor:
    """Tracks live steps, costs, audit traces, and 3-way kill switch state."""

    def __init__(self, base_dir: Path, run_id: str) -> None:
        self.base_dir = base_dir
        self.run_id = run_id
        self.traces_dir = base_dir / "traces"
        self.traces_dir.mkdir(parents=True, exist_ok=True)

        self.jsonl_path = self.traces_dir / "audit_trail.jsonl"
        self.log_path = self.traces_dir / "audit_trail.log"
        self.kill_flag_path = base_dir / "kill_switch.flag"
        self.checkpoint_path = base_dir / "checkpoint.json"

        self.step_count = 0
        self.cost_usd = 0.0
        self.consecutive_errors = 0
        self.injection_attempts = 0
        self.halted = False
        self.halt_reason = ""

        self.max_errors = int(os.getenv("MAX_CONSECUTIVE_ERRORS", "3"))
        self.max_injections = int(os.getenv("MAX_INJECTION_ATTEMPTS", "5"))

        # Register OS signal handlers (Ctrl+C / SIGTERM)
        signal.signal(signal.SIGINT, self._handle_signal)
        signal.signal(signal.SIGTERM, self._handle_signal)

    def _handle_signal(self, signum: int, _frame: Any) -> None:
        self.halted = True
        self.halt_reason = f"OS signal received ({signum})"

    def check_kill_switch(self, current_item: str = "", pending_count: int = 0) -> None:
        """Verify all 3 kill switches: flag file, OS signal, and circuit breaker."""
        if self.kill_flag_path.exists():
            self.halted = True
            self.halt_reason = "Manual kill_switch.flag detected"
        elif self.consecutive_errors >= self.max_errors:
            self.halted = True
            self.halt_reason = f"Circuit breaker: {self.consecutive_errors} consecutive errors"
        elif self.injection_attempts >= self.max_injections:
            self.halted = True
            self.halt_reason = f"Circuit breaker: {self.injection_attempts} injection attempts"

        if self.halted:
            self.save_checkpoint(current_item=current_item, pending_count=pending_count)
            self.log_event(
                step="KILL_SWITCH",
                tool="monitor.check_kill_switch",
                decision="HALTED",
                detail=f"{self.halt_reason} | Cancelled {pending_count} pending item(s)",
            )
            raise KillSwitchTriggered(self.halt_reason)

    def save_checkpoint(self, current_item: str, pending_count: int) -> None:
        """Persist safe recovery state when halted."""
        checkpoint = {
            "run_id": self.run_id,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "status": "HALTED",
            "reason": self.halt_reason,
            "steps_completed": self.step_count,
            "cost_usd": round(self.cost_usd, 4),
            "last_item": current_item,
            "cancelled_pending_items": pending_count,
        }
        self.checkpoint_path.write_text(json.dumps(checkpoint, indent=2), encoding="utf-8")

    def log_event(self, step: str, tool: str, decision: str, detail: str, cost: float = 0.0) -> None:
        """Print live terminal status and append to JSONL + readable log."""
        self.step_count += 1
        self.cost_usd += cost
        ts = datetime.now(timezone.utc).isoformat()

        record = {
            "timestamp": ts,
            "run_id": self.run_id,
            "step_number": self.step_count,
            "step": step,
            "tool": tool,
            "decision": decision,
            "detail": detail,
            "cost_usd": round(self.cost_usd, 4),
        }

        with self.jsonl_path.open("a", encoding="utf-8") as jf:
            jf.write(json.dumps(record) + "\n")

        line = (
            f"[{ts}] STEP {self.step_count:02d} | {step:<14} | "
            f"{decision:<11} | cost=${self.cost_usd:.4f} | {detail}"
        )
        with self.log_path.open("a", encoding="utf-8") as lf:
            lf.write(line + "\n")

        print(line, flush=True)
