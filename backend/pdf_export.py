import io

from reportlab.lib.pagesizes import LETTER
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_LEFT
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib import colors


def generate_pdf(text: str, style_blocks: list[dict] | None = None) -> bytes:
    """
    Generate a PDF from tailored resume text.

    When style_blocks is provided (extracted from the original PDF via
    resume_parser), the output will mirror the original resume's visual
    styling — font sizes, bold/italic weights, and heading structure.

    Falls back to a heuristic plain style when style_blocks is absent.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=LETTER,
        leftMargin=0.85 * inch,
        rightMargin=0.85 * inch,
        topMargin=0.85 * inch,
        bottomMargin=0.85 * inch,
    )

    if style_blocks:
        story = _build_styled_story(text, style_blocks)
    else:
        story = _build_plain_story(text)

    doc.build(story)
    return buffer.getvalue()


def _build_styled_story(text: str, style_blocks: list[dict]) -> list:
    """
    Map tailored text lines onto the original style_blocks to preserve formatting.

    Strategy: collapse the original spans into a per-line style profile, then
    assign each output line a style from that profile (cycling modularly if the
    tailored resume is longer or shorter than the original).
    """
    output_lines = [l for l in text.splitlines() if l.strip()]
    story = []

    style_profile = _build_style_profile(style_blocks)
    n = len(style_profile)

    for i, line in enumerate(output_lines):
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 4))
            continue

        # Cycle through the original profile so long resumes don't lose styling
        profile = (
            style_profile[i % n]
            if n > 0
            else {"font_size": 10, "is_bold": False, "is_italic": False}
        )

        font_size = profile["font_size"]
        is_bold = profile["is_bold"]
        is_italic = profile["is_italic"]

        if is_bold and is_italic:
            font_name = "Helvetica-BoldOblique"
        elif is_bold:
            font_name = "Helvetica-Bold"
        elif is_italic:
            font_name = "Helvetica-Oblique"
        else:
            font_name = "Helvetica"

        style = ParagraphStyle(
            name=f"line_{i}",
            fontName=font_name,
            fontSize=font_size,
            leading=font_size * 1.35,
            alignment=TA_LEFT,
            textColor=colors.black,
            # Add a small gap before bold headings to preserve visual breathing room
            spaceBefore=2 if is_bold and font_size >= 11 else 0,
            spaceAfter=0,
        )

        safe = (
            stripped
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        story.append(Paragraph(safe, style))

    return story


def _build_style_profile(blocks: list[dict]) -> list[dict]:
    """
    Collapse span-level style_blocks into a per-line style profile.

    Spans that share the same page and whose y-origins are within 3 points of
    each other are treated as belonging to the same visual line. The dominant
    style for each line is the span with the largest font size; is_bold is set
    if ANY span on the line is bold, is_italic if ALL spans are italic.
    """
    if not blocks:
        return []

    # Group spans into visual lines
    lines: list[list[dict]] = []
    current_line = [blocks[0]]

    for block in blocks[1:]:
        prev = current_line[-1]
        same_page = block["page"] == prev["page"]
        same_y = abs(block["origin_y"] - prev["origin_y"]) < 3
        if same_page and same_y:
            current_line.append(block)
        else:
            lines.append(current_line)
            current_line = [block]
    lines.append(current_line)

    profile = []
    for line_spans in lines:
        text = " ".join(s["text"] for s in line_spans).strip()
        if not text:
            continue
        dominant = max(line_spans, key=lambda s: s["font_size"])
        profile.append({
            # Clamp to a sane range so edge-case PDFs don't produce tiny/huge text
            "font_size": max(7.0, min(dominant["font_size"], 24.0)),
            "is_bold": any(s["is_bold"] for s in line_spans),
            "is_italic": all(s["is_italic"] for s in line_spans),
        })

    return profile


def _build_plain_story(text: str) -> list:
    """Fallback: heuristic plain-styled PDF when no original style data is available."""
    story = []
    for line in text.splitlines():
        stripped = line.strip()
        if not stripped:
            story.append(Spacer(1, 4))
            continue

        is_heading = len(stripped) <= 60 and (
            stripped.isupper() or stripped.endswith(":")
        )
        font = "Helvetica-Bold" if is_heading else "Helvetica"
        size = 11 if is_heading else 10

        style = ParagraphStyle(
            name="plain",
            fontName=font,
            fontSize=size,
            leading=size * 1.4,
            alignment=TA_LEFT,
            textColor=colors.black,
        )
        safe = (
            stripped
            .replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
        )
        story.append(Paragraph(safe, style))

    return story
