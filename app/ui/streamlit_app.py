import json
from pathlib import Path

import streamlit as st
import sys
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parents[2]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))
from app.agent.triage_agent import run_triage
from app.models import Incident

st.set_page_config(page_title="TraceGuard AI", layout="wide")
st.title("TraceGuard AI — Incident Triage & Verified Patch Agent")
st.caption("Open Innovation Track · Future AGI Hacks")

data_path = Path("data/incidents/sample_incidents.json")
incidents = json.loads(data_path.read_text(encoding="utf-8")) if data_path.exists() else []

if not incidents:
    st.warning("No sample incidents found in data/incidents/sample_incidents.json")
    st.stop()

options = {
    f"{item['incident_id']} — {item['service']} ({item['severity']})": item
    for item in incidents
}
selected_label = st.selectbox("Select an incident scenario", list(options.keys()))
selected = options[selected_label]

col1, col2 = st.columns(2)
with col1:
    st.subheader("Raw Logs")
    st.code(selected["raw_logs"], language="text")
with col2:
    st.subheader("Config Snippet")
    st.code(selected["config_snippet"], language="yaml")

if st.button("Run TraceGuard Triage", type="primary"):
    with st.spinner("Running closed-loop triage and policy verification..."):
        report = run_triage(Incident(**selected))

    st.divider()
    m1, m2, m3 = st.columns(3)
    m1.metric("Status", report.status)
    m2.metric("Confidence", f"{report.confidence:.0%}")
    m3.metric("Attempts", str(report.attempts))

    st.write("**Root Cause:**", report.root_cause)
    st.write("**Trace ID (Future AGI):**", f"`{report.trace_id}`")

    st.subheader("Proposed Unified Diff")
    st.code(report.patch.unified_diff, language="diff")
    st.write("**Rollback Plan:**", report.patch.rollback_plan)

    if report.verification.passed:
        st.success(report.verification.notes)
    else:
        violations = ", ".join(report.verification.policy_violations)
        st.error(f"{report.verification.notes} Violations: {violations}")
