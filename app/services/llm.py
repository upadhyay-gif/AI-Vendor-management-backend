"""Claude-backed evidence extraction & scoring for a single rubric dimension.

The model is asked to read the concatenated vendor document text and return a 1-5 raw
score *plus a verbatim evidence snippet* for the given dimension. If no supporting
artifact exists, it must flag the claim as unattested (which drives a point deduction).

This is the assessment platform's core LLM call; it uses structured tool-use so the
output is schema-validated rather than free-text parsed.
"""

from __future__ import annotations

import json
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

_DIMENSION_TOOL = {
    "name": "record_dimension_score",
    "description": "Record the 1-5 score and supporting evidence for one rubric dimension.",
    "input_schema": {
        "type": "object",
        "properties": {
            "raw_score": {
                "type": "integer",
                "minimum": 1,
                "maximum": 5,
                "description": "1=Initial/High-Risk, 5=Optimized/Fully Regulated.",
            },
            "rationale": {"type": "string", "description": "Why this score was assigned."},
            "evidence_snippet": {
                "type": "string",
                "description": "Verbatim quote from the documents supporting the score. "
                "Empty string if no supporting artifact exists.",
            },
            "source_page": {"type": "string", "description": "Page/section reference, if known."},
            "is_unattested": {
                "type": "boolean",
                "description": "True if the score relies on unverified vendor claims with no artifact.",
            },
        },
        "required": ["raw_score", "rationale", "evidence_snippet", "is_unattested"],
    },
}


def score_dimension_with_llm(
    *,
    dimension_label: str,
    guidance_prompt: str,
    scoring_criteria: dict,
    document_text: str,
) -> dict:
    """Return a dict matching the `record_dimension_score` schema.

    Falls back to a neutral, unattested result if no API key is configured so the
    pipeline remains runnable in local/dev environments without Anthropic access.
    """
    if not settings.ANTHROPIC_API_KEY:
        logger.warning("ANTHROPIC_API_KEY not set; returning stub dimension score.")
        return {
            "raw_score": 1,
            "rationale": "LLM not configured; defaulting to high-risk pending human review.",
            "evidence_snippet": "",
            "source_page": "",
            "is_unattested": True,
        }

    import anthropic

    client = anthropic.Anthropic(api_key=settings.ANTHROPIC_API_KEY)

    criteria_text = "\n".join(f"  Score {k}: {v}" for k, v in sorted(scoring_criteria.items()))
    system = (
        "You are an AI vendor risk assessor for Hong Kong schools under EDB/PDPO rules. "
        "Score strictly and conservatively. Never inflate a score without a verbatim "
        "supporting quote from the documents. Unverified vendor marketing claims must be "
        "flagged as unattested. Use the record_dimension_score tool to respond."
    )
    user = (
        f"DIMENSION: {dimension_label}\n"
        f"GUIDANCE: {guidance_prompt}\n"
        f"SCORING SCALE:\n{criteria_text}\n\n"
        f"VENDOR DOCUMENTS:\n\"\"\"\n{document_text[:100_000]}\n\"\"\""
    )

    response = client.messages.create(
        model=settings.LLM_MODEL,
        max_tokens=settings.LLM_MAX_TOKENS,
        system=system,
        tools=[_DIMENSION_TOOL],
        tool_choice={"type": "tool", "name": "record_dimension_score"},
        messages=[{"role": "user", "content": user}],
    )

    for block in response.content:
        if block.type == "tool_use" and block.name == "record_dimension_score":
            return block.input  # already schema-shaped

    # Defensive fallback if the model returned no tool call.
    logger.error("LLM returned no tool_use block: %s", json.dumps([b.type for b in response.content]))
    return {
        "raw_score": 1,
        "rationale": "LLM did not return a structured score; flagged for human review.",
        "evidence_snippet": "",
        "source_page": "",
        "is_unattested": True,
    }
