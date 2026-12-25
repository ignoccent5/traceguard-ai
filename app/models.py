from typing import Literal
from pydantic import BaseModel, Field


class Incident(BaseModel):
    incident_id: str
    service: str
    severity: Literal["SEV-1", "SEV-2", "SEV-3"]
    raw_logs: str
    config_snippet: str


class PatchProposal(BaseModel):
    summary: str
    unified_diff: str
    rollback_plan: str
    touches_iam_wildcard: bool = False
    touches_destructive_sql: bool = False


class VerificationResult(BaseModel):
    passed: bool
    policy_violations: list[str] = Field(default_factory=list)
    notes: str = ""


class TriageReport(BaseModel):
    incident_id: str
    root_cause: str
    confidence: float = Field(ge=0.0, le=1.0)
    attempts: int
    status: Literal["VERIFIED_READY", "ESCALATED_TO_HUMAN"]
    patch: PatchProposal
    verification: VerificationResult
    trace_id: str
