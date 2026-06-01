from pathlib import Path

from schemas.submission import SubmissionFacts


def retrieve_context(facts: SubmissionFacts, guidelines_path: Path) -> list[str]:
    """Retrieve small relevant guideline snippets using deterministic keywords."""
    guidelines = guidelines_path.read_text(encoding="utf-8")
    sections = [section.strip() for section in guidelines.split("\n## ") if section.strip()]
    relevant: list[str] = []

    for section in sections:
        normalized = section.lower()
        if facts.product.replace("_", " ") in normalized:
            relevant.append(section)
        elif not facts.loss_runs_available and "missing information" in normalized:
            relevant.append(section)
        elif facts.renewal and "renewals" in normalized:
            relevant.append(section)
        elif facts.broker_target_premium_usd >= 0 and "pricing adequacy" in normalized:
            relevant.append(section)

    return relevant or sections[:1]
