from app.agents.state import DebugState
from langgraph.errors import NodeError
from langgraph.types import Command


def log_error_handler(
    state: DebugState,
    error: NodeError
):
    # print("Log Agent failed after all retries!")
        return {
            "log_status": "failed",
            "log_error": str(error.error),
            "log_findings": []
        }
    # return Command(
    #     update={
    #         "log_status": "failed",
    #         "log_error": str(error.error),
    #         "log_findings": []
    #     },
    #     goto="code"
    # )