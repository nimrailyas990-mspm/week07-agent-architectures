"""Shared workflow state passed between tasks."""

from dataclasses import dataclass, field
from typing import Any


@dataclass
class WorkflowState:
    request: str
    data: dict[str, Any] = field(default_factory=dict)
    log: list[str] = field(default_factory=list)
    status: str = "running"  # running | completed | failed | needs_clarification | awaiting_approval
    error: str | None = None

    def record(self, message: str) -> None:
        self.log.append(message)

    def fail(self, error: str) -> "WorkflowState":
        self.status = "failed"
        self.error = error
        self.record(f"FAILED: {error}")
        return self
