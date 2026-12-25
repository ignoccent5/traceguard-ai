import re

from app.models import PatchProposal, VerificationResult

FORBIDDEN_PATTERNS: list[tuple[str, str]] = [
    (r"rm\s+-rf\s+/", "Destructive filesystem delete detected"),
    (r"drop\s+table\s+", "Destructive SQL DROP TABLE detected"),
    (r'"Action"\s*:\s*"\*"', "Overly permissive IAM wildcard action"),
]


def verify_patch(patch: PatchProposal) -> VerificationResult:
    """Runs deterministic safety and formatting checks on a proposed patch."""
    violations: list[str] = []
    combined = f"{patch.summary}\n{patch.unified_diff}".lower()

    for pattern, reason in FORBIDDEN_PATTERNS:
        if re.search(pattern, combined, flags=re.IGNORECASE):
            violations.append(reason)

    if patch.touches_iam_wildcard:
        violations.append("Flagged IAM wildcard change")
    if patch.touches_destructive_sql:
        violations.append("Flagged destructive SQL change")
    if not patch.unified_diff.strip().startswith("---"):
        violations.append("Patch is not a valid unified diff")

    passed = len(violations) == 0
    notes = (
        "All deterministic safety checks passed."
        if passed
        else "Blocked by policy gate."
    )
    return VerificationResult(
        passed=passed,
        policy_violations=violations,
        notes=notes,
    )
