import uuid
import streamlit as st
from app.rag.index_repo import main as index_repo
from app.graph.workflow import debug_graph

st.set_page_config(page_title="TraceMind", layout="wide")
st.title("TraceMind — Multi-Agent Codebase Debugging")


@st.cache_resource
def init_index():
    index_repo("sample_microservices")


init_index()

with st.form("incident_form"):
    incident_id = st.text_input("Incident ID", value="INC-001")
    affected_service = st.text_input("Affected Service", value="order-service")
    error_message = st.text_input(
        "Error Message", value="Payment processing failed: ConnectionTimeout"
    )
    trace_id = st.text_input("Trace ID", value="trace-89231")
    submitted = st.form_submit_button("Investigate")

if submitted:
    with st.spinner("Running multi-agent investigation..."):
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
            config={"configurable": {"thread_id": f"st-{uuid.uuid4().hex[:8]}"}},
        )

    st.subheader("Probable Root Cause")
    st.write(result["root_cause"])
    st.metric("Confidence", result["confidence"])
    st.subheader("Full Report")
    st.text(result["final_report"])