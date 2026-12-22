from langgraph.types import interrupt
from app.agents.state import DebugState
def apply_fix_agent(state: DebugState):
    approved = interrupt({
        "question": "Approve applying recommended fix?",
        "incident_id": state["incident_id"],
        "root_cause": state["root_cause"],        
    })
    if approved:
        status_msg = "Fix APPROVED by developer (ready for PR)"
    else:
        status_msg = "Fix REJECTED by developer (manual review required)"
    return{
        "final_report": f"{state['final_report']}\n\nAction Status: {status_msg}"
    }