# from langgraph.graph import StateGraph, START, END
# from app.agents.state import DebugState
# from app.agents.log_agent import log_agent
# from app.agents.code_agent import code_agent
# from app.agents.root_cause import root_cause_agent
# from langgraph.types import RetryPolicy
# from app.agents.error_handler import log_error_handler

# from app.graph.router import route_after_code
# from app.agents.code_recovery import code_recovery

# builder = StateGraph(DebugState)
# #register agent as graph nodes

# builder.add_node("logs", log_agent,
#         retry_policy=RetryPolicy(
#         max_attempts=3,
#         initial_interval=1.0,
#         backoff_factor=2.0,
#         max_interval=5.0,
#         jitter=False,
#         retry_on=ConnectionError
#     )
# )
# builder.add_node("code", code_agent)
# builder.add_node("code_recovery",code_recovery)
# builder.add_node("error_recovery", log_error_handler)
# builder.add_node("root_cause", root_cause_agent)
# #excecution flow -->
# #changing to paralled execution as logs and code are not dependent on their findings and code need to wait for log to get completede
# # builder.add_edge(START,"logs")
# # builder.add_edge(START,"code")
# # builder.add_edge(["logs","code"],"root_cause")
# # builder.add_edge("root_cause",END)

# builder.add_edge(START, "logs")
# builder.add_edge(START, "code")
# builder.add_edge(["logs","code"],"root_cause")
# # builder.add_edge("code", "root_cause")
# builder.add_conditional_edges(
#     "code",
#     route_after_code,
#     {
#         "root_cause":"root_cause",
#         "code_recovery":"code_recovery"
#     }
# )
# builder.add_edge("code_recovery","root_cause")
# builder.add_edge("root_cause", END)
# debug_graph = builder.compile()


from langgraph.graph import StateGraph, START, END
from app.agents.state import DebugState
from app.agents.log_agent import log_agent
from app.agents.code_agent import code_agent
from app.agents.root_cause import root_cause_agent
from langgraph.types import RetryPolicy
from app.agents.error_handler import log_error_handler

from langgraph.checkpoint.memory import InMemorySaver
from langgraph.checkpoint.sqlite import SqliteSaver
from contextlib import ExitStack
from app.agents.fix_agent import apply_fix_agent
builder = StateGraph(DebugState)

builder.add_node(
    "logs",
    log_agent,
    retry_policy=RetryPolicy(
        max_attempts=3,
        initial_interval=1.0,
        backoff_factor=2.0,
        max_interval=5.0,
        jitter=False,
        retry_on=ConnectionError
    ),
    error_handler=log_error_handler
)

builder.add_node("code", code_agent)
builder.add_node("root_cause", root_cause_agent)
builder.add_node("apply_fix", apply_fix_agent)
# Parallel execution
builder.add_edge(START, "logs")
builder.add_edge(START, "code")

# Synchronize both agents
builder.add_edge(["logs", "code"], "root_cause")

builder.add_edge("root_cause", "apply_fix")
builder.add_edge("apply_fix",END)
# memory = InMemorySaver()
# debug_graph = builder.compile(
#     checkpointer=memory
# )
db_context = ExitStack()
memory = db_context.enter_context(
    SqliteSaver.from_conn_string("tracemind.db")
)


debug_graph = builder.compile(
    checkpointer=memory
)
