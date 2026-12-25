# TraceGuard AI — System Architecture

TraceGuard AI is a closed-loop incident response agent designed for the **Open Innovation** track of **Future AGI Hacks**. Instead of returning unverified text suggestions, it turns raw production logs and config snippets into grounded root-cause diagnoses, minimal unified `diff` patches, and policy-verified remediations—with **Future AGI** acting as the tracing and evaluation control plane.

## 1. End-to-End Request Flow

1. **Incident Trigger (`app/ui/streamlit_app.py` or `POST /triage` in `app/main.py`)**  
   A user or automated alert submits an `Incident` payload conforming to the Pydantic schema in `app/models.py` (`incident_id`, `service`, `severity`, `raw_logs`, `config_snippet`).

2. **Evidence Extraction Tools (`app/tools/`)**  
   - `log_parser.py` extracts HTTP `4xx`/`5xx` status codes, exception lines, and timeout signals.
   - `config_reader.py` slices the relevant config/YAML snippet to keep context focused and grounded.

3. **Closed-Loop Triage Agent (`app/agent/triage_agent.py`)**  
   - Synthesizes a structured root-cause summary anchored in extracted evidence.
   - Produces a `PatchProposal` containing a summary, unified `diff`, and explicit rollback plan.

4. **Deterministic Safety & Policy Gate (`app/tools/patch_verifier.py`)**  
   Every proposed patch passes through strict, non-LLM checks before approval:
   - Blocks destructive filesystem commands (e.g., `rm -rf /`).
   - Blocks destructive SQL statements (e.g., `DROP TABLE`).
   - Blocks overly permissive IAM wildcards (`"Action": "*"` or flagged fields).
   - Rejects malformed patches that are not valid unified diffs.

5. **Self-Correction Retry Loop**  
   If verification fails, the policy violations feed back into the agent for up to `MAX_PATCH_RETRIES` attempts (configured in `app/config.py`). If the patch still fails after exhausting retries, the report status is set to `ESCALATED_TO_HUMAN`.

6. **Structured Output (`TriageReport`)**  
   Returns status (`VERIFIED_READY` or `ESCALATED_TO_HUMAN`), confidence score, attempt count, unified diff, rollback plan, verification notes, and the `trace_id`.

## 2. Future AGI Control Plane (Tracing & Evals)

- **Distributed Tracing (`app/telemetry.py`)**  
  `trace_span` wraps each phase (`triage_incident`, `extract_evidence`, `verify_patch`, `retry_patch`) so latency, retries, and policy blocks can be inspected end-to-end in Future AGI. Replace the logger hook with your exact Future AGI SDK tracer from the participant guide.
- **Offline Evaluation Harness (`scripts/run_evals.py`)**  
  Runs versioned evaluation passes (e.g., `--version v1-baseline` vs `--version v2-guarded`) against `data/evals/golden_eval_set.jsonl`, which mixes valid remediations and adversarial failure cases (IAM wildcard escalation, destructive SQL, filesystem wipes, malformed diffs).

## 3. Component Map

| Layer | File | Responsibility |
| :--- | :--- | :--- |
| API | `app/main.py` | FastAPI endpoints (`/health`, `/triage`) |
| UI | `app/ui/streamlit_app.py` | Interactive incident selector, diff viewer, and status dashboard |
| Config | `app/config.py` | Environment settings via `pydantic-settings` |
| Schemas | `app/models.py` | `Incident`, `PatchProposal`, `VerificationResult`, `TriageReport` |
| Tools | `app/tools/*.py` | Log parsing, config slicing, deterministic patch verification |
| Agent | `app/agent/triage_agent.py` | Diagnose → propose → verify → retry orchestration |
| Observability | `app/telemetry.py` | Trace span wrapper for Future AGI integration |
| Evals & Tests | `scripts/run_evals.py`, `tests/test_patch_verifier.py` | Golden dataset scoring and unit tests |
