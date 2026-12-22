from app.agents.state import DebugState
from langgraph.runtime import Runtime
from pathlib import Path
LOG_FILE = Path("sample_microservices/app.log")
#retry

def log_agent(state:DebugState, runtime:Runtime):
    attempt = runtime.execution_info.node_attempt
    print(f"Log Agent - Attempt {attempt}")
    if attempt == 1:
        raise ConnectionError("Log server temporilay unavailable")
    print("Log server connected. Investigating logs...")
    if not LOG_FILE.exists():
        return{
            "log_findings": [],
            "findings": [],
            "log_status": "failed",
            "log_error": f"Log file not found: {LOG_FILE}"
        }
    lines = LOG_FILE.read_text(encoding="utf-8").splitlines()
    matches = [line for line in lines if state["trace_id"] in line]
    if not matches:
        matches = [line for line in lines if state["affected_service"] in line]
    if not matches:
        return {
            "log_findings": ["No matching log entries found."],
            "findings": [],
            "log_status": "success",
            "log_error": "",
        }
    return {
        "log_findings": matches,
        "findings": matches,
        "log_status": "success",
        "log_error": "",
    }


