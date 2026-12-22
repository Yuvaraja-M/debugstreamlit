from typing import TypedDict, Annotated
import operator
class DebugState(TypedDict):
    incident_id: str
    error_message: str
    affected_service: str
    trace_id: str

    log_findings: list[str]
    code_findings: list[str]
    findings:Annotated[list[str], operator.add]

    root_cause: str
    confidence: float
    final_report: str
    log_status: str
    log_error: str
    code_status: str
    code_error: str
    