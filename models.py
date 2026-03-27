from typing import Literal
from pydantic import BaseModel, Field


class SlideContent(BaseModel):
    slide_type: Literal["title", "content", "summary"]
    title: str
    subtitle: str | None = None
    bullets: list[str] = Field(default_factory=list)
    speaker_notes: str = ""


class DeckContent(BaseModel):
    deck_title: str
    slides: list[SlideContent]
