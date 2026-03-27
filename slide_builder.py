from pptx import Presentation
from pptx.util import Pt
from pptx.enum.text import PP_ALIGN
from pptx.dml.color import RGBColor
from pptx.oxml.ns import qn
from lxml import etree

import theme
from models import DeckContent, SlideContent


# ---------------------------------------------------------------------------
# Public entry point
# ---------------------------------------------------------------------------

def build_presentation(deck: DeckContent, output_path: str, template_path: str | None = None) -> None:
    if template_path:
        prs = Presentation(template_path)
        _build_with_template(prs, deck)
    else:
        prs = Presentation()
        prs.slide_width = theme.SLIDE_WIDTH
        prs.slide_height = theme.SLIDE_HEIGHT
        _build_with_default_theme(prs, deck)

    prs.save(output_path)


# ---------------------------------------------------------------------------
# Template-based rendering (uses the template's existing slide layouts)
# ---------------------------------------------------------------------------

def _build_with_template(prs: Presentation, deck: DeckContent) -> None:
    layouts = {l.name: l for l in prs.slide_layouts}

    def _get_layout(preferred: list[str]):
        for name in preferred:
            for key in layouts:
                if name.lower() in key.lower():
                    return layouts[key]
        return prs.slide_layouts[0]

    title_layout   = _get_layout(["Title Slide", "title slide"])
    content_layout = _get_layout(["Title and Content", "content"])
    summary_layout = _get_layout(["Title and Content", "content"])

    # Remove all pre-existing slides from the template
    rId_list = [s.rId for s in prs.slides._sldIdLst]
    for rId in rId_list:
        prs.part.drop_rel(rId)
    prs.slides._sldIdLst.clear()

    for slide_data in deck.slides:
        match slide_data.slide_type:
            case "title":
                slide = prs.slides.add_slide(title_layout)
                _fill_placeholders(slide, title=slide_data.title, subtitle=slide_data.subtitle)
            case "content":
                slide = prs.slides.add_slide(content_layout)
                _fill_placeholders(slide, title=slide_data.title, bullets=slide_data.bullets)
            case "summary":
                slide = prs.slides.add_slide(summary_layout)
                _fill_placeholders(slide, title=slide_data.title, bullets=slide_data.bullets)

        _add_speaker_notes(slide, slide_data.speaker_notes)


def _fill_placeholders(slide, title: str = "", subtitle: str | None = None, bullets: list[str] | None = None) -> None:
    for ph in slide.placeholders:
        idx = ph.placeholder_format.idx
        if idx == 0:  # title
            ph.text = title
        elif idx == 1:  # body / subtitle
            if subtitle:
                ph.text = subtitle
            elif bullets:
                tf = ph.text_frame
                tf.clear()
                for i, bullet in enumerate(bullets):
                    p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                    p.text = bullet
                    p.level = 0


# ---------------------------------------------------------------------------
# Default dark-navy theme rendering (manual drawing with blank layout)
# ---------------------------------------------------------------------------

def _build_with_default_theme(prs: Presentation, deck: DeckContent) -> None:
    blank_layout = prs.slide_layouts[6]

    for slide_data in deck.slides:
        slide = prs.slides.add_slide(blank_layout)
        _set_background(slide, theme.COLORS["background"])

        match slide_data.slide_type:
            case "title":
                _build_title_slide(slide, slide_data)
            case "content":
                _build_content_slide(slide, slide_data)
            case "summary":
                _build_summary_slide(slide, slide_data)

        _add_speaker_notes(slide, slide_data.speaker_notes)


def _build_title_slide(slide, data: SlideContent) -> None:
    t = theme.TITLE_SLIDE
    # Background band
    _add_rect(slide, 0, t["band_top"], theme.SLIDE_WIDTH, t["band_height"], theme.COLORS["accent"])
    # Title
    tf = _add_textbox(slide, t["title_left"], t["title_top"], t["title_width"], t["title_height"])
    _set_text(tf, data.title, theme.FONT["deck_title"], bold=True,
               color=theme.COLORS["text_primary"], align=PP_ALIGN.CENTER)
    # Subtitle
    if data.subtitle:
        stf = _add_textbox(slide, t["title_left"], t["subtitle_top"], t["title_width"], t["subtitle_height"])
        _set_text(stf, data.subtitle, theme.FONT["deck_subtitle"],
                   color=theme.COLORS["text_secondary"], align=PP_ALIGN.CENTER)


def _build_content_slide(slide, data: SlideContent) -> None:
    c = theme.CONTENT_SLIDE
    _add_rect(slide, c["title_left"], c["bar_top"], c["title_width"], c["bar_height"], theme.COLORS["highlight"])
    tf = _add_textbox(slide, c["title_left"], c["title_top"], c["title_width"], c["title_height"])
    _set_text(tf, data.title, theme.FONT["slide_title"], bold=True, color=theme.COLORS["text_primary"])
    _add_bullets(slide, data.bullets)


def _build_summary_slide(slide, data: SlideContent) -> None:
    c = theme.CONTENT_SLIDE
    # Use highlight color bar for summary distinction
    _add_rect(slide, 0, c["bar_top"] - c["bar_height"], theme.SLIDE_WIDTH,
              c["bar_height"] * 3, theme.COLORS["highlight"])
    tf = _add_textbox(slide, c["title_left"], c["title_top"], c["title_width"], c["title_height"])
    _set_text(tf, data.title, theme.FONT["slide_title"], bold=True, color=theme.COLORS["text_primary"])
    _add_bullets(slide, data.bullets)


def _add_bullets(slide, bullets: list[str]) -> None:
    c = theme.CONTENT_SLIDE
    body_tf = _add_textbox(slide, c["body_left"], c["body_top"], c["body_width"], c["body_height"])
    body_tf.word_wrap = True
    tf = body_tf.text_frame
    tf.clear()
    for i, bullet in enumerate(bullets):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(6)
        # Teal bullet character
        dot_run = p.add_run()
        dot_run.text = "• "
        dot_run.font.size = theme.FONT["body"]
        dot_run.font.color.rgb = theme.COLORS["bullet_dot"]
        dot_run.font.name = theme.DEFAULT_FONT
        # Bullet text
        text_run = p.add_run()
        text_run.text = bullet
        text_run.font.size = theme.FONT["body"]
        text_run.font.color.rgb = theme.COLORS["text_primary"]
        text_run.font.name = theme.DEFAULT_FONT


# ---------------------------------------------------------------------------
# Shared helpers
# ---------------------------------------------------------------------------

def _set_background(slide, color: RGBColor) -> None:
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def _add_rect(slide, left, top, width, height, color: RGBColor):
    from pptx.util import Emu
    from pptx.enum.shapes import MSO_SHAPE_TYPE
    shape = slide.shapes.add_shape(1, left, top, width, height)  # 1 = MSO_SHAPE.RECTANGLE
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    shape.line.fill.background()  # no border
    return shape


def _add_textbox(slide, left, top, width, height):
    from pptx.util import Emu
    txBox = slide.shapes.add_textbox(left, top, width, height)
    return txBox


def _set_text(txBox, text: str, font_size: Pt, bold: bool = False,
              color: RGBColor = None, align: PP_ALIGN = PP_ALIGN.LEFT) -> None:
    tf = txBox.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.alignment = align
    run = p.add_run()
    run.text = text
    run.font.size = font_size
    run.font.bold = bold
    run.font.name = theme.DEFAULT_FONT
    if color:
        run.font.color.rgb = color


def _add_speaker_notes(slide, notes_text: str) -> None:
    if not notes_text:
        return
    notes_slide = slide.notes_slide
    tf = notes_slide.notes_text_frame
    tf.text = notes_text
