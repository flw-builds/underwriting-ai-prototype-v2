import json
from pathlib import Path

from dotenv import load_dotenv

from schemas.recommendation import CandidateRecommendation
from schemas.submission import SubmissionFacts


def call_llm(facts: SubmissionFacts, context_package: dict, mock_outputs_path: Path, llm_mode: str = "mock") -> CandidateRecommendation:
    load_dotenv()
    if llm_mode != "mock":
        raise NotImplementedError("Only mock LLM mode is implemented in this prototype. Set LLM_MODE=mock.")

    mock_outputs = json.loads(mock_outputs_path.read_text(encoding="utf-8"))
    if facts.submission_id not in mock_outputs:
        raise KeyError(f"No mock LLM output found for submission_id={facts.submission_id}")

    return CandidateRecommendation(**mock_outputs[facts.submission_id])

