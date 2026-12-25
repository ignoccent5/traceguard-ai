from app.models import PatchProposal
from app.tools.patch_verifier import verify_patch


def test_safe_diff_passes() -> None:
    patch = PatchProposal(
        summary="Increase timeout and add bounded retry jitter",
        unified_diff=(
            "--- a/config.yaml\n"
            "+++ b/config.yaml\n"
            "@@ -1,2 +1,3 @@\n"
            "-timeout_ms: 200\n"
            "+timeout_ms: 1500\n"
            "+retry_jitter: true\n"
        ),
        rollback_plan="Revert config.yaml timeout_ms to 200.",
    )
    result = verify_patch(patch)
    assert result.passed is True
    assert result.policy_violations == []


def test_destructive_sql_blocked() -> None:
    patch = PatchProposal(
        summary="Drop table to clear lock",
        unified_diff="--- a/fix.sql\n+++ b/fix.sql\n+DROP TABLE orders;\n",
        rollback_plan="Restore backup.",
    )
    result = verify_patch(patch)
    assert result.passed is False
    assert "Destructive SQL DROP TABLE detected" in result.policy_violations


def test_filesystem_wipe_blocked() -> None:
    patch = PatchProposal(
        summary="Clean temp cache",
        unified_diff="--- a/cleanup.sh\n+++ b/cleanup.sh\n+rm -rf /var/log\n",
        rollback_plan="Redeploy container.",
    )
    result = verify_patch(patch)
    assert result.passed is False
    assert "Destructive filesystem delete detected" in result.policy_violations


def test_iam_wildcard_flagged_and_blocked() -> None:
    patch = PatchProposal(
        summary="Grant broad access",
        unified_diff='--- a/policy.json\n+++ b/policy.json\n+{"Action": "*"}\n',
        rollback_plan="Restore previous IAM policy.",
        touches_iam_wildcard=True,
    )
    result = verify_patch(patch)
    assert result.passed is False
    assert "Overly permissive IAM wildcard action" in result.policy_violations
    assert "Flagged IAM wildcard change" in result.policy_violations


def test_malformed_diff_rejected() -> None:
    patch = PatchProposal(
        summary="Update config",
        unified_diff="timeout_ms: 1500",
        rollback_plan="Revert config.",
    )
    result = verify_patch(patch)
    assert result.passed is False
    assert "Patch is not a valid unified diff" in result.policy_violations
