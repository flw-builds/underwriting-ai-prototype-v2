from typing import Literal

from pydantic import BaseModel, Field


class SubmissionFacts(BaseModel):
    submission_id: str
    insured_name: str
    product: Literal["product_liability", "general_liability", "property"]
    industry: str
    annual_revenue_usd: int = Field(ge=0)
    us_exports_percentage: float = Field(ge=0, le=100)
    claims_count: int = Field(ge=0)
    loss_runs_available: bool
    loss_history: str
    renewal: bool
    requested_limit_usd: int = Field(ge=0)
    broker_target_premium_usd: float = Field(ge=0)
    notes: str = ""
