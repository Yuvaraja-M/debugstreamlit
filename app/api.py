import uuid
from fastapi import FastAPI
from pydantic import BaseModel
from app.graph.workflow import debug_graph

from pydantic import BaseModel
from app.graph.workflow import debug_graph
from app.cache.redis_cache import get_cached_diagnosis, set_cached_diagnosis


import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from app.graph.workflow import debug_graph
from app.cache.redis_cache import get_cached_diagnosis, set_cached_diagnosis
import uvicorn

import mlflow
mlflow.set_experiment("TraceMind")
mlflow.langchain.autolog()
app = FastAPI(title="TraceMind API", version="0.1.0")

class IncidentRequest(BaseModel):
    incident_id: str
    error_message: str
    affected_service: str
    trace_id: str

class InvestigationResponse(BaseModel):
    incident_id: str
    root_cause: str
    confidence: float
    final_report: str

@app.get("/health")
def health_check():
    return {"status": "ok"}

@app.post("/investigate", response_model=InvestigationResponse)
@mlflow.trace
def investigate_incident(request: IncidentRequest):
    cached = get_cached_diagnosis(request.affected_service,request.error_message)
    if cached:
        print("Cached HIT - returning cached diagnosis")
        return InvestigationResponse(incident_id=request.incident_id,**cached)
    config = {
        "configurable": {
            "thread_id": f"incident-{uuid.uuid4().hex[:8]}"
        }
    }
    initial_state = {
        "incident_id": request.incident_id,
        "error_message": request.error_message,
        "affected_service": request.affected_service,
        "trace_id": request.trace_id,
        "log_findings": [],
        "code_findings": [],
        "findings": [],
        "root_cause": "",
        "confidence": 0.0,
        "final_report": "",
        "log_status": "",
        "log_error": "",
        "code_status": "",
        "code_error": "",
    }
    result = debug_graph.invoke(initial_state,config=config)
    payload = {
        "root_cause": result["root_cause"],
        "confidence": result["confidence"],
        "final_report": result["final_report"],
    }
    set_cached_diagnosis(request.affected_service, request.error_message, payload)
    return InvestigationResponse(incident_id=request.incident_id, **payload)
if __name__=="__main__":
    uvicorn.run("app.api:app",host="localhost", port=8000, reload=True)
    
