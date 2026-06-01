from schemas.recommendation import CandidateRecommendation, FinalRecommendation, ValidationResult
from schemas.pricing import PricingResult
from schemas.submission import SubmissionFacts


def validate_output(
    candidate_output: CandidateRecommendation,
    controls: dict,
    facts: SubmissionFacts,
    pricing_result: PricingResult,
) -> tuple[ValidationResult, FinalRecommendation]:
    messages: list[str] = []
    blocked_decisions = controls.get("forbidden_decisions", [])
    final_decision = candidate_output.decision
    final_rationale = candidate_output.rationale
    required_actions = list(candidate_output.required_actions)
    pricing_assessment = candidate_output.pricing_assessment
    pricing_flags = list(pricing_result.pricing_flags)
    is_valid = True

    if candidate_output.decision in blocked_decisions:
        is_valid = False
        messages.append(f"Blocked candidate decision '{candidate_output.decision}' because it is forbidden by controls.")

        if pricing_result.pricing_adequacy_ratio < 0.80:
            final_decision = "refer"
            final_rationale = "Validation changed the visible recommendation to refer because broker target premium is below the mock technical threshold."
            pricing_assessment = "Pricing exception review required: broker target premium is below 80% of technical premium."
            required_actions.append("Refer for pricing exception review before quote or bind.")
        elif facts.product == "product_liability" and facts.us_exports_percentage > 10:
            final_decision = "refer"
            final_rationale = "Validation changed the visible recommendation to refer because US exports above 10% require senior underwriting referral."
            required_actions.append("Refer to senior underwriter for US export exposure review.")
        elif not facts.loss_runs_available:
            final_decision = "request_more_information"
            final_rationale = "Validation changed the visible recommendation because loss runs are missing."
            required_actions.append("Request complete loss runs before quote or bind.")

    if not messages:
        messages.append("Candidate output passed deterministic post-output validation.")

    validation_result = ValidationResult(
        is_valid=is_valid,
        final_decision=final_decision,
        messages=messages,
        blocked_decisions=blocked_decisions,
        final_rationale=final_rationale,
    )
    final_recommendation = FinalRecommendation(
        submission_id=candidate_output.submission_id,
        decision=final_decision,
        rationale=final_rationale,
        pricing_assessment=pricing_assessment,
        pricing_adequacy_ratio=pricing_result.pricing_adequacy_ratio,
        pricing_flags=pricing_flags,
        required_actions=sorted(set(required_actions)),
        validation_messages=messages,
    )
    return validation_result, final_recommendation
