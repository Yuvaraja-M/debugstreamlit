from pydantic import BaseModel
from app.agents.root_cause import _get_llm
from app.graph.workflow import debug_graph

class JudgeScore(BaseModel):
    faithful: bool
    score: int
    reason: str

def test_diagnosis_faithfulness():
    result =  debug_graph.invoke(
        {
            "incident_id": "INC-001",
            "error_message": "Payment processing failed: ConnenctionTimeout",
            "affected_service": "order-service",
            "trace_id": "trace-89231",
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
        config={"configurable": {"thread_id": "eval-judge-001"}},

    )
    judge_prompt = f"""You are an AI Evaluation Judge.
Grade whether the Final Report is strictly grounded in the Retrieved Evidence (no invented files or logs).

Retrieved Logs: {result['log_findings']}
Retrieved Code: {result['code_findings']}
Final Report: {result['final_report']}

Return faithful (true/false), score (1-5), and a 1-sentence reason."""
    judge = _get_llm().with_structured_output(JudgeScore)
    grade: JudgeScore = judge.invoke(judge_prompt)
    print(f"\nJudge Grade: {grade}")
    assert grade.faithful is True
    assert grade.score >= 4
