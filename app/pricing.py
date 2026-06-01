from schemas.pricing import PricingResult
from schemas.submission import SubmissionFacts


def calculate_mock_pricing(facts: SubmissionFacts) -> PricingResult:
    """Calculate a transparent toy technical premium for architecture demo only."""
    base_rate = 0.004
    product_factor = 1.25 if facts.product == "product_liability" else 1.0
    territory_factor = 1.35 if facts.us_exports_percentage > 10 else 1.0
    claims_factor = 1.25 if facts.claims_count >= 3 else 1.0
    limit_factor = 1.15 if facts.requested_limit_usd >= 5_000_000 else 1.0

    technical_premium = (
        facts.annual_revenue_usd
        * base_rate
        * product_factor
        * territory_factor
        * claims_factor
        * limit_factor
    )
    technical_premium = round(technical_premium, 2)
    adequacy_ratio = round(facts.broker_target_premium_usd / technical_premium, 3) if technical_premium else 0

    pricing_flags: list[str] = []
    if adequacy_ratio < 0.80:
        pricing_flags.append("Broker target premium is below technical threshold")

    return PricingResult(
        broker_target_premium_usd=facts.broker_target_premium_usd,
        technical_premium_usd=technical_premium,
        pricing_adequacy_ratio=adequacy_ratio,
        pricing_flags=pricing_flags,
        rating_factors={
            "base_rate": base_rate,
            "product_factor": product_factor,
            "territory_factor": territory_factor,
            "claims_factor": claims_factor,
            "limit_factor": limit_factor,
        },
    )
