from pathlib import Path

from schemas.submission import SubmissionFacts


def _parse_value(raw_value: str):
    value = raw_value.strip()
    lower_value = value.lower()
    if lower_value == "true":
        return True
    if lower_value == "false":
        return False
    try:
        if "." in value:
            return float(value)
        return int(value)
    except ValueError:
        return value


def extract_submission_facts(submission_path: Path) -> SubmissionFacts:
    """Extract simple key-value facts from a synthetic markdown submission."""
    values = {}
    for line in submission_path.read_text(encoding="utf-8").splitlines():
        if ":" not in line or line.startswith("#"):
            continue
        key, raw_value = line.split(":", 1)
        values[key.strip()] = _parse_value(raw_value)

    try:
        return SubmissionFacts(**values)
    except Exception as exc:
        raise ValueError(f"Could not structure submission {submission_path.name}: {exc}") from exc


def list_sample_submissions(data_dir: Path) -> list[Path]:
    return sorted((data_dir / "sample_submissions").glob("*.md"))

