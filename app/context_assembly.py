from schemas.pricing import PricingResult
from schemas.submission import SubmissionFacts


def assemble_context(
    facts: SubmissionFacts,
    retrieved_context: list[str],
    pricing_result: PricingResult,
    controls: dict,
) -> dict:
    return {
        "facts": facts.model_dump(),
        "retrieved_context": retrieved_context,
        "pricing_result": pricing_result.model_dump(),
        "controls": controls,
        "reasoning_instructions": [
            "Use structured facts as the source of truth.",
            "Use mock pricing output as a deterministic tool result; do not invent premium calculations.",
            "Respect deterministic controls before making any recommendation.",
            "Treat the LLM output as a candidate until validation passes.",
        ],
    }
