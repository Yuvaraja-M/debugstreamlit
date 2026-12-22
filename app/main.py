from app.graph.workflow import debug_graph
from app.graph.workflow import db_context
from langgraph.types import Command

import uuid
config = {
    "configurable": {
        "thread_id": "incident-{uuid.uuid4().hex[:8]}"
    }
}

incident = {
    "incident_id": "INC-001",
    "error_message": "Payment processing failed: ConnectionTimeout",
    "affected_service": "order-service",
    "trace_id": "trace-89231",
    "log_findings": [],
    "code_findings": [],
    "root_cause": "",
    "confidence": 0.0,
    "final_report": "",
    "log_status": "",
    "log_error": "",
    "code_status": "",
    "code_error": "",
    "findings": []
}
try:
    result = debug_graph.invoke(incident, config=config)
    if "__interrupt__" in result:
        print("\n-====Approval Required====")
        print(result['__interrupt__'][0].value)
        choice = input("Approve fix? (y/n): ").strip().lower() == "y"
        result = debug_graph.invoke(Command(resume=choice),config=config)
    print("\n========== FINAL REPORT ==========")
    print(result["final_report"])
    print("Confidence:", result["confidence"])

finally:
    db_context.close()