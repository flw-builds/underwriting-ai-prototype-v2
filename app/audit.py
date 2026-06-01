from datetime import datetime, timezone

from schemas.recommendation import CandidateRecommendation, FinalRecommendation, ValidationResult
from schemas.pricing import PricingResult
from schemas.submission import SubmissionFacts


def create_audit_log_entry(
    facts: SubmissionFacts,
    context_package: dict,
    pricing_result: PricingResult,
    controls: dict,
    candidate_output: CandidateRecommendation,
    validation_result: ValidationResult,
    final_recommendation: FinalRecommendation,
) -> dict:
    return {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "submission_id": facts.submission_id,
        "model_mode": "mock",
        "model_version": "mock-underwriting-v1",
        "ruleset_version": controls.get("ruleset_version"),
        "facts": facts.model_dump(),
        "retrieved_context_count": len(context_package.get("retrieved_context", [])),
        "pricing_result": pricing_result.model_dump(),
        "controls_triggered": controls.get("controls_triggered", []),
        "candidate_output": candidate_output.model_dump(),
        "validation_result": validation_result.model_dump(),
        "final_recommendation": final_recommendation.model_dump(),
        "workflow_action": "display_recommendation_only",
    }
