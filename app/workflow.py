from pathlib import Path

from app.audit import create_audit_log_entry
from app.context_assembly import assemble_context
from app.controls import apply_pre_reasoning_controls
from app.input_structuring import extract_submission_facts
from app.pricing import calculate_mock_pricing
from app.reasoning import call_llm
from app.retrieval import retrieve_context
from app.validation import validate_output


PROJECT_ROOT = Path(__file__).resolve().parents[1]
DATA_DIR = PROJECT_ROOT / "data"


def run_underwriting_workflow(submission_path: Path, llm_mode: str = "mock") -> dict:
    facts = extract_submission_facts(submission_path)
    retrieved_context = retrieve_context(facts, DATA_DIR / "sample_guidelines.md")
    pricing_result = calculate_mock_pricing(facts)
    controls = apply_pre_reasoning_controls(facts, pricing_result)
    context_package = assemble_context(facts, retrieved_context, pricing_result, controls)
    candidate_output = call_llm(facts, context_package, DATA_DIR / "mock_llm_outputs.json", llm_mode=llm_mode)
    validation_result, final_recommendation = validate_output(candidate_output, controls, facts, pricing_result)
    audit_log_entry = create_audit_log_entry(
        facts=facts,
        context_package=context_package,
        pricing_result=pricing_result,
        controls=controls,
        candidate_output=candidate_output,
        validation_result=validation_result,
        final_recommendation=final_recommendation,
    )

    return {
        "facts": facts,
        "retrieved_context": retrieved_context,
        "pricing_result": pricing_result,
        "context_package": context_package,
        "controls": controls,
        "candidate_output": candidate_output,
        "validation_result": validation_result,
        "final_recommendation": final_recommendation,
        "audit_log_entry": audit_log_entry,
    }
