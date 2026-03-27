import json
import anthropic
from models import DeckContent
from exceptions import GenerationError

SYSTEM_PROMPT = """You are an expert presentation designer. You create clear, professional slide decks.

Rules:
- The first slide MUST be type "title" with a title and subtitle.
- The last slide MUST be type "summary" with 3-5 concise recap bullets and no subtitle.
- All slides in between MUST be type "content" with exactly 3-5 bullet points each.
- Bullet points must be concise, parallel in structure, and jargon-free.
- Speaker notes must be 2-3 sentences expanding on the slide content.
- Never use markdown formatting (**, *, #, -, etc.) inside any string values.
- Produce exactly the number of slides requested."""

OUTPUT_SCHEMA = {
    "type": "json_schema",
    "json_schema": {
        "name": "slide_deck",
        "strict": True,
        "schema": {
            "type": "object",
            "additionalProperties": False,
            "required": ["deck_title", "slides"],
            "properties": {
                "deck_title": {"type": "string"},
                "slides": {
                    "type": "array",
                    "items": {
                        "type": "object",
                        "additionalProperties": False,
                        "required": ["slide_type", "title", "subtitle", "bullets", "speaker_notes"],
                        "properties": {
                            "slide_type": {
                                "type": "string",
                                "enum": ["title", "content", "summary"]
                            },
                            "title": {"type": "string"},
                            "subtitle": {"type": ["string", "null"]},
                            "bullets": {
                                "type": "array",
                                "items": {"type": "string"}
                            },
                            "speaker_notes": {"type": "string"}
                        }
                    }
                }
            }
        }
    }
}


def _build_user_prompt(topic: str, num_slides: int, source_text: str | None) -> str:
    if source_text:
        return (
            f"Generate a {num_slides}-slide deck based on the following text:\n\n"
            f"{source_text}\n\n"
            f"Structure: 1 title slide, {num_slides - 2} content slides, 1 summary slide."
        )
    return (
        f"Generate a {num_slides}-slide deck on the topic: {topic!r}.\n"
        f"Structure: 1 title slide, {num_slides - 2} content slides, 1 summary slide."
    )


def generate_deck(topic: str, num_slides: int, source_text: str | None = None) -> DeckContent:
    client = anthropic.Anthropic()

    try:
        response = client.messages.create(
            model="claude-opus-4-6",
            max_tokens=8192,
            system=SYSTEM_PROMPT,
            messages=[
                {
                    "role": "user",
                    "content": _build_user_prompt(topic, num_slides, source_text)
                }
            ],
            extra_body={"betas": ["interleaved-thinking-2025-05-14"]},
        )
    except anthropic.APIError as e:
        raise e  # re-raise typed anthropic errors for main.py to handle

    text_block = next(
        (b for b in response.content if b.type == "text"), None
    )
    if text_block is None:
        raise GenerationError("Claude returned no text content.")

    try:
        raw = json.loads(text_block.text)
    except json.JSONDecodeError as e:
        raise GenerationError("Claude returned invalid JSON.", cause=e)

    return DeckContent.model_validate(raw)
