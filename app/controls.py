from schemas.pricing import PricingResult
from schemas.submission import SubmissionFacts


def apply_pre_reasoning_controls(facts: SubmissionFacts, pricing_result: PricingResult) -> dict:
    controls_triggered: list[str] = []
    forbidden_decisions: list[str] = []

    if facts.product == "product_liability" and facts.us_exports_percentage > 10:
        controls_triggered.append("Senior underwriting referral required: product liability with US exports above 10%.")
        forbidden_decisions.extend(["quote", "bind"])

    if not facts.loss_runs_available:
        controls_triggered.append("Loss runs missing: quote and bind are blocked until claim evidence is provided.")
        forbidden_decisions.extend(["quote", "bind"])

    if pricing_result.pricing_adequacy_ratio < 0.80:
        controls_triggered.append("Pricing exception review required: broker target below technical threshold.")
        forbidden_decisions.extend(["quote", "bind"])

    return {
        "ruleset_version": "synthetic-rules-v1",
        "controls_triggered": controls_triggered,
        "forbidden_decisions": sorted(set(forbidden_decisions)),
    }
