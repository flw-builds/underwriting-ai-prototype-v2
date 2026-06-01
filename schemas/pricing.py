from pydantic import BaseModel, Field


class PricingResult(BaseModel):
    broker_target_premium_usd: float = Field(ge=0)
    technical_premium_usd: float = Field(ge=0)
    pricing_adequacy_ratio: float = Field(ge=0)
    pricing_flags: list[str] = []
    rating_factors: dict[str, float]

