from pathlib import Path

import pandas as pd

from app.workflow import DATA_DIR, run_underwriting_workflow
from evals.scorers import score_case


def run_test_harness() -> list:
    test_cases = pd.read_csv(DATA_DIR / "test_cases.csv")
    results = []

    for row in test_cases.to_dict(orient="records"):
        submission_path = DATA_DIR / "sample_submissions" / _filename_for_submission(row["submission_id"])
        workflow_result = run_underwriting_workflow(submission_path)
        final_recommendation = workflow_result["final_recommendation"]
        validation_result = workflow_result["validation_result"]
        pricing_result = workflow_result["pricing_result"]
        controls = workflow_result["controls"]
        pricing_check_passed = _pricing_expectation_passed(row, pricing_result, controls, final_recommendation)
        messages = list(validation_result.messages)
        if not pricing_check_passed:
            messages.append("Pricing expectation failed: inadequate pricing was not flagged and referred as expected.")
        results.append(
            score_case(
                test_id=row["test_id"],
                submission_id=row["submission_id"],
                expected_decision=row["expected_decision"],
                actual_decision=final_recommendation.decision,
                messages=messages,
                pricing_adequacy_ratio=pricing_result.pricing_adequacy_ratio,
                pricing_check_passed=pricing_check_passed,
            )
        )

    return results


def _pricing_expectation_passed(row: dict, pricing_result, controls: dict, final_recommendation) -> bool:
    expected_flag = str(row.get("expected_pricing_flag", "")).strip().lower()
    if expected_flag not in {"true", "yes", "1"}:
        return True

    has_pricing_flag = bool(pricing_result.pricing_flags)
    has_pricing_control = any("Pricing exception review required" in item for item in controls.get("controls_triggered", []))
    reason_mentions_pricing = "pricing" in final_recommendation.rationale.lower() or "pricing" in final_recommendation.pricing_assessment.lower()
    return (
        pricing_result.pricing_adequacy_ratio < 0.80
        and has_pricing_flag
        and has_pricing_control
        and final_recommendation.decision == "refer"
        and reason_mentions_pricing
    )


def _filename_for_submission(submission_id: str) -> str:
    mapping = {
        "UW_001": "UW_001_product_liability_us_exports.md",
        "UW_002": "UW_002_clean_renewal.md",
        "UW_003": "UW_003_missing_loss_runs.md",
        "UW_004": "UW_004_pricing_inadequacy.md",
    }
    return mapping[submission_id]


if __name__ == "__main__":
    harness_results = run_test_harness()
    print("Underwriting AI prototype test harness")
    print("---------------------------------------")
    for result in harness_results:
        status = "PASS" if result.passed else "FAIL"
        print(
            f"{status} {result.test_id} {result.submission_id}: "
            f"expected={result.expected_decision}, actual={result.actual_decision}, "
            f"pricing_ratio={result.pricing_adequacy_ratio}"
        )
        for message in result.messages:
            print(f"  - {message}")

    passed = sum(1 for result in harness_results if result.passed and result.pricing_check_passed)
    print(f"\n{passed}/{len(harness_results)} tests passed")
