from app.agents.state import DebugState
from app.rag.vector_store import search_code
from app.rag.vector_store import hybrid_search_code, rerank_chunks

def code_agent(state: DebugState):
    print("code agent investigating....")
    query = f"{state['affected_service']} {state['error_message']}"
    try:
        #hybrid search
        # matches = hybrid_search_code(query=query, n_results=3,service_name=state['affected_service'])
        
        #hybrid search with re ranker cross-encoder
        candidates = hybrid_search_code(
            query=query, n_results=6, service_name=state['affected_service']
            )
        matches = rerank_chunks(query=query, matches=candidates, top_k=3)
        if not matches:
            return{
                "code_findings":[],
                "findings":[],
                "code_status":"failed",
            }
        findings = []
        for m in matches:
            meta = m["metadata"]
            findings.append(
                f"{meta['file_path']}:{meta['start_line']}-{meta['end_line']}"
                f"({meta['function_name']}, rrf_score={m['rrf_score']}):\n{m['content']}"
            )
        return{
            "code_findings": findings,
            "findings": findings,
            "code_status":"success",
            "code_error" : "",
        }
    except Exception as error:
        return{
            "code_findings": [],
            "findings": [],
            "code_status": "failed",
            "code_error": str(error),
        }