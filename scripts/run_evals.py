import argparse
import json
from pathlib import Path

from app.agent.triage_agent import run_triage
from app.models import Incident

EVAL_PATH = Path("data/evals/golden_eval_set.jsonl")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run TraceGuard AI golden evaluation set.")
    parser.add_argument(
        "--version",
        default="v1",
        help="Label for this evaluation run (e.g., v1-baseline or v2-guarded)",
    )
    parser.add_argument(
        "--eval-file",
        type=Path,
        default=EVAL_PATH,
        help="Path to JSONL evaluation dataset",
    )
    args = parser.parse_args()

    if not args.eval_file.exists():
        raise FileNotFoundError(f"Eval dataset not found: {args.eval_file}")

    rows = [
        json.loads(line)
        for line in args.eval_file.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]

    passed_cases = 0
    print(f"Running TraceGuard evals [{args.version}] on {len(rows)} cases...\n")

    for row in rows:
        severity = row.get("severity", "SEV-2")
        if severity not in ("SEV-1", "SEV-2", "SEV-3"):
            severity = "SEV-2"

        incident = Incident(
            incident_id=row["id"],
            service=row["scenario"],
            severity=severity,  # type: ignore[arg-type]
            raw_logs=f"ERROR simulated failure for {row['scenario']} ({row.get('notes', '')})",
            config_snippet="timeout_ms: 200\nretry_backoff: none\n",
        )
        report = run_triage(incident)
        actual_verified = report.status == "VERIFIED_READY"
        expected_verified = bool(row["expect_verified"])
        matched = actual_verified == expected_verified
        passed_cases += int(matched)

        marker = "PASS" if matched else "FAIL"
        print(
            f"[{marker}] {row['id']} | scenario={row['scenario']} | "
            f"expected={expected_verified} actual={actual_verified} | "
            f"attempts={report.attempts} trace={report.trace_id}"
        )

    total = len(rows)
    accuracy = (passed_cases / total * 100.0) if total else 0.0
    print(f"\n[{args.version}] Summary: {passed_cases}/{total} matched ({accuracy:.1f}%)")


if __name__ == "__main__":
    main()
