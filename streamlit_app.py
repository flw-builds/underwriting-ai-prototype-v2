from pathlib import Path

import pandas as pd
import streamlit as st
from dotenv import dotenv_values

from app.input_structuring import list_sample_submissions
from app.workflow import DATA_DIR, run_underwriting_workflow
from evals.test_harness import run_test_harness


st.set_page_config(page_title="Underwriting AI Prototype", layout="wide")


SECTION_HELP = {
    "Case overview": "This case overview shows the selected workflow run and the demo settings used to produce the results.",
    "Selected sample submission": "This is the synthetic raw submission used as the starting point for the workflow.",
    "Extracted facts": "The app converts the submission into structured underwriting facts that later steps can use.",
    "Retrieved underwriting context": "This represents simplified RAG/context retrieval: the relevant underwriting guidance used to assess the case.",
    "Pricing output": "The mock pricing module compares the broker target premium with an internal technical premium and calculates pricing adequacy.",
    "Controls triggered": "Deterministic rules are applied before and after the LLM. These controls restrict what the AI is allowed to recommend.",
    "Candidate AI output": "This is the mock LLM's initial recommendation before validation. It may be wrong or impermissible.",
    "Validation result": "The validation layer checks whether the candidate output breaches any controls or required workflow rules.",
    "Final visible recommendation": "This is the recommendation the user should rely on after controls and validation have been applied.",
    "Audit log entry": "This records the facts, context, pricing result, controls, candidate output, validation result, and final recommendation for traceability.",
    "Evaluation and feedback": "The test harness runs synthetic cases through the workflow and checks whether the final outputs match expected decisions.",
}


def _section(title: str):
    st.subheader(title)
    st.caption(SECTION_HELP[title])


def _display_json(title: str, value, expanded: bool = False):
    _section(title)
    with st.expander("Show details", expanded=expanded):
        st.json(value)


def _llm_mode() -> str:
    env_values = dotenv_values(".env")
    return env_values.get("LLM_MODE", "mock")


st.title("Underwriting AI Decision-Support Prototype")
st.caption("Synthetic data only. Mock LLM mode by default. No production underwriting actions are performed.")

sample_paths = list_sample_submissions(DATA_DIR)
sample_labels = {path.stem: path for path in sample_paths}
selected_label = st.sidebar.selectbox("Sample submission", list(sample_labels.keys()))
llm_mode = st.sidebar.selectbox("LLM mode", ["mock"], index=0)

if _llm_mode() != "mock":
    st.sidebar.warning("Only mock mode is implemented. The UI will run with mock mode.")

selected_path: Path = sample_labels[selected_label]
raw_submission = selected_path.read_text(encoding="utf-8")
result = run_underwriting_workflow(selected_path, llm_mode=llm_mode)

input_tab, context_tab, controls_tab, final_tab, eval_tab = st.tabs(
    [
        "Input",
        "Context and pricing",
        "Controls and AI output",
        "Final decision and audit",
        "Evaluation",
    ]
)

with input_tab:
    _section("Case overview")
    overview_cols = st.columns(3)
    overview_cols[0].metric("Selected case", selected_label)
    overview_cols[1].metric("LLM mode", llm_mode)
    overview_cols[2].metric("Source file", selected_path.name)

    _section("Selected sample submission")
    with st.expander("Show raw submission", expanded=True):
        st.code(raw_submission, language="markdown")

    _display_json("Extracted facts", result["facts"].model_dump(), expanded=True)

with context_tab:
    _section("Retrieved underwriting context")
    with st.expander("Show retrieved guidance", expanded=True):
        for snippet in result["retrieved_context"]:
            st.markdown(snippet)

    pricing = result["pricing_result"]
    _section("Pricing output")
    metric_cols = st.columns(3)
    metric_cols[0].metric("Broker target", f"${pricing.broker_target_premium_usd:,.0f}")
    metric_cols[1].metric("Technical premium", f"${pricing.technical_premium_usd:,.0f}")
    metric_cols[2].metric("Adequacy ratio", f"{pricing.pricing_adequacy_ratio:.3f}")
    with st.expander("Show rating factors and pricing flags", expanded=True):
        st.write("Rating factors")
        st.json(pricing.rating_factors)
        st.write("Pricing flags")
        st.write(pricing.pricing_flags or ["No pricing flags triggered."])

with controls_tab:
    _display_json("Controls triggered", result["controls"], expanded=True)
    _display_json("Candidate AI output", result["candidate_output"].model_dump(), expanded=True)
    _display_json("Validation result", result["validation_result"].model_dump(), expanded=True)

with final_tab:
    _section("Final visible recommendation")
    final = result["final_recommendation"]
    st.success(final.decision.replace("_", " ").title())
    st.write(final.rationale)
    st.write("Pricing assessment")
    st.write(final.pricing_assessment)
    st.write("Required actions")
    st.write(final.required_actions)

    _section("Audit log entry")
    with st.expander("Show audit log JSON", expanded=False):
        st.json(result["audit_log_entry"])

with eval_tab:
    _section("Evaluation and feedback")
    if st.button("Run test harness"):
        harness_results = run_test_harness()
        st.dataframe(pd.DataFrame([item.model_dump() for item in harness_results]), use_container_width=True)
