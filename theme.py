from pptx.util import Pt, Inches
from pptx.dml.color import RGBColor

# Slide dimensions (widescreen 16:9)
SLIDE_WIDTH = Inches(13.33)
SLIDE_HEIGHT = Inches(7.5)

# Color palette — dark navy + teal accent
COLORS = {
    "background":     RGBColor(0x1A, 0x1A, 0x2E),  # deep navy
    "accent":         RGBColor(0x16, 0x21, 0x3E),  # mid navy (title bg band)
    "highlight":      RGBColor(0x0F, 0x3D, 0x7F),  # blue accent bar
    "text_primary":   RGBColor(0xFF, 0xFF, 0xFF),  # white
    "text_secondary": RGBColor(0xAA, 0xBB, 0xCC),  # muted blue-grey
    "bullet_dot":     RGBColor(0x4E, 0xC9, 0xB0),  # teal
}

# Font sizes
FONT = {
    "deck_title":    Pt(40),
    "deck_subtitle": Pt(22),
    "slide_title":   Pt(28),
    "body":          Pt(18),
}

DEFAULT_FONT = "Calibri"

# Geometry — title slide
TITLE_SLIDE = {
    "band_top":      Inches(2.2),
    "band_height":   Inches(3.0),
    "title_top":     Inches(2.5),
    "title_left":    Inches(1.0),
    "title_width":   Inches(11.33),
    "title_height":  Inches(1.5),
    "subtitle_top":  Inches(4.2),
    "subtitle_height": Inches(1.0),
}

# Geometry — content slides
CONTENT_SLIDE = {
    "title_top":       Inches(0.4),
    "title_left":      Inches(0.6),
    "title_width":     Inches(12.0),
    "title_height":    Inches(1.0),
    "bar_top":         Inches(1.35),
    "bar_height":      Inches(0.06),
    "body_top":        Inches(1.6),
    "body_left":       Inches(0.6),
    "body_width":      Inches(12.0),
    "body_height":     Inches(5.5),
}
