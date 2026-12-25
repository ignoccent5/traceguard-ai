from fastapi import FastAPI
from app.agent.triage_agent import run_triage
from app.models import Incident, TriageReport

app = FastAPI(title="TraceGuard AI", version="0.1.0")


@app.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/triage", response_model=TriageReport)
def triage_endpoint(incident: Incident) -> TriageReport:
    return run_triage(incident)
