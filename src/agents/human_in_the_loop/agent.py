"""Human-in-the-loop: consequential actions (registration changes) need explicit approval."""

import hashlib
import json
from dataclasses import dataclass
from datetime import datetime, timezone


@dataclass
class Approval:
    approved_by: str
    request_version: str
    approved_at: str


def request_version(request: dict) -> str:
    """Fingerprint of the exact request that was approved."""
    return hashlib.sha256(json.dumps(request, sort_keys=True).encode()).hexdigest()[:12]


def approve(request: dict, approver: str) -> Approval:
    return Approval(
        approved_by=approver,
        request_version=request_version(request),
        approved_at=datetime.now(timezone.utc).isoformat(timespec="seconds"),
    )


def submit_registration(request: dict, approval: Approval | None) -> dict:
    """Only execute the registration change if THIS version of the request was approved."""
    if approval is None:
        return {"status": "awaiting_approval", "message": "Registration change requires human approval."}
    if approval.request_version != request_version(request):
        # A changed request does not inherit approval from an earlier version.
        return {"status": "approval_invalid", "message": "Request changed after approval. Re-approval required."}
    return {
        "status": "submitted",
        "courses": request["courses"],
        "audit": {"approved_by": approval.approved_by, "approved_at": approval.approved_at, "version": approval.request_version},
    }
