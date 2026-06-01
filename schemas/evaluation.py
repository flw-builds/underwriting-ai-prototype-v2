from pydantic import BaseModel


class EvaluationCase(BaseModel):
    test_id: str
    submission_id: str
    expected_decision: str
    scenario: str


class EvaluationResult(BaseModel):
    test_id: str
    submission_id: str
    expected_decision: str
    actual_decision: str
    pricing_adequacy_ratio: float | None = None
    pricing_check_passed: bool = True
    passed: bool
    messages: list[str]
