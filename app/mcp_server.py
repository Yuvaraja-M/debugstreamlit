from pathlib import Path
from mcp.server.mcpserver import MCPServer
from app.rag.vector_store import hybrid_search_code,rerank_chunks
from app.graph.workflow import debug_graph

mcp =  MCPServer("TraceMind")

@mcp.tool()
def search_codebase(query: str, service_name: str = "")-> list[dict]:
    """Search microservice code using hybrid search (chromadb+bm25) and cross-encode reranking"""
    svc = service_name or None
    candidates = hybrid_search_code(query=query, n_results=6, service_name=svc)
    return rerank_chunks(query=query, matches=candidates, top_k=3)
@mcp.tool()
def get_trace_logs(trace_id: str) -> list[str]:
    """Fetch log lines matching a trace_id from sample_microservices/app.log."""
    log_file = Path("sample_microservices/app.log")
    if not log_file.exists():
        return [f"Log file not found : {log_file}"]
    lines = log_file.read_text(encoding="utf-8").splitlines()
    return [line for line in lines if trace_id in line]
@mcp.tool()
def investigate_incident(
    incident_id: str,
    error_message: str,
    affected_service: str,
    trace_id: str,    
)-> dict:
    """Run the full TraceMind LangGraph investigation."""
    result = debug_graph.invoke(
        {
            "incident_id": incident_id,
            "error_message": error_message,
            "affected_service": affected_service,
            "trace_id": trace_id,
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
        },
        config={"configurable": {"thread_id": f"mcp-{incident_id}"}},
    )
    return {
        "root_cause": result["root_cause"],
        "confidence": result["confidence"],
        "final_report": result["final_report"],
    }
if __name__ == "__main__":
    mcp.run()