from app.agents.state import DebugState
from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from pydantic import BaseModel
import os
load_dotenv()
# model_name = os.getenv("OLLAMA_MODEL", "llama3:latest")
# llm = ChatOllama(model=model_name, temperature=0)

def _get_llm():
    provider = os.getenv("LLM_PROVIDER","ollama").lower()
    if provider == "groq":
        from langchain_groq import ChatGroq
        print("$$$$$GROQ MODEL is called$$$$$")
        return ChatGroq(
            model = os.getenv("GROQ_MODEL","llama-3.1-8b-instant"),
            temperature= 0.3,
        )
    return ChatOllama(
        model=os.getenv("OLLAMA_MODEL","qwen2.5-coder:3b"),
        temperature = 0.2,
    )
class DiagnosisSchema(BaseModel):
    verified_evidence: list[str]
    probable_root_cause: str
    recommended_fix: list[str]
def root_cause_agent(state: DebugState):
    print("Root cause agent analyzing findings...")

    log_ok = state["log_status"] == "success"
    code_ok = state["code_status"] == "success"

    if log_ok and code_ok:
        confidence = 0.85
    elif log_ok or code_ok:
        confidence = 0.5
    else:
        return {
            "root_cause": "Inconclusive - both log and code investigations failed",
            "confidence": 0.0,
            "final_report": "Both log and code investigations failed.",
        }
    prompt = f"""
    You are a senior SRE debugging a production incident.
    Be concise and distinguish verified evidence from hypotheses.

    Incident: {state['incident_id']}
    Service: {state['affected_service']}
    Error: {state['error_message']}

    Log Findings:
    {state['log_findings']}
    
    Code Findings:
    {state['code_findings']}
"""
    # model_name = os.getenv("OLLAMA_MODEL", "llama3:latest")
    llm = _get_llm()
    try:
        # model_name = model_namellm = ChatOllama(model=model_name, temperature=0)
        structured_llm = llm.with_structured_output(DiagnosisSchema)
        
        result: DiagnosisSchema = structured_llm.invoke(prompt)
        print(type(result))
        root_cause = result.probable_root_cause
        final_report = (
            f"Verified Evidence:\n- " + "\n- ".join(result.verified_evidence)
            + f"\n\nProbable Root Cause:\n{result.probable_root_cause}"
            + f"\n\nRecommended Fix:\n- " + "\n- ".join(result.recommended_fix)
        )
    except Exception:
        # Fallback if the local model fails structured JSON output
        response = llm.invoke(prompt)
        root_cause = state["error_message"]
        final_report = response.content
        
    return {
        "root_cause": root_cause,
        "confidence": confidence,
        "final_report": final_report,
    }
