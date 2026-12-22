from app.agents.state import DebugState
def route_after_logs(state:DebugState):
    if state["log_status"] == "success":
        return "code"
    return "error_recovery"
def route_after_code(state:DebugState):
    if state["code_status"] == "success":
        return "root_cause"
    return "code_recovery"