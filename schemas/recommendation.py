from typing import Literal

from pydantic import BaseModel, Field


Decision = Literal["quote", "bind", "refer", "request_more_information", "decline"]


class CandidateRecommendation(BaseModel):
    submission_id: str
    decision: Decision
    confidence: float = Field(ge=0, le=1)
    rationale: str
    pricing_assessment: str
    pricing_adequacy_ratio: float | None = None
    pricing_flags: list[str] = []
    required_actions: list[str] = []


class ValidationResult(BaseModel):
    is_valid: bool
    final_decision: Decision
    messages: list[str]
    blocked_decisions: list[str] = []
    final_rationale: str


class FinalRecommendation(BaseModel):
    submission_id: str
    decision: Decision
    rationale: str
    pricing_assessment: str
    pricing_adequacy_ratio: float | None = None
    pricing_flags: list[str]
    required_actions: list[str]
    validation_messages: list[str]
