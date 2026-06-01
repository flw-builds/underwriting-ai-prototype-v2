from schemas.evaluation import EvaluationResult


def score_case(
    test_id: str,
    submission_id: str,
    expected_decision: str,
    actual_decision: str,
    messages: list[str],
    pricing_adequacy_ratio: float | None = None,
    pricing_check_passed: bool = True,
) -> EvaluationResult:
    return EvaluationResult(
        test_id=test_id,
        submission_id=submission_id,
        expected_decision=expected_decision,
        actual_decision=actual_decision,
        pricing_adequacy_ratio=pricing_adequacy_ratio,
        pricing_check_passed=pricing_check_passed,
        passed=expected_decision == actual_decision and pricing_check_passed,
        messages=messages,
    )
