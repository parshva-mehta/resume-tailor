import fitz  # pymupdf


def parse_resume(file_bytes: bytes) -> dict:
    """
    Extract structured text and style metadata from a PDF.

    Returns a dict with:
      - 'plain_text': str  — all text joined for the LLM
      - 'blocks': list[dict] — per-span style data for PDF reconstruction

    Each block dict contains:
      text, font_size, is_bold, is_italic, font_name, origin_y, page

    Raises ValueError for empty input, unreadable PDFs, or image-only PDFs.
    """
    if not file_bytes:
        raise ValueError("Empty file provided.")

    try:
        doc = fitz.open(stream=file_bytes, filetype="pdf")
    except Exception as exc:
        raise ValueError(f"Failed to open PDF: {exc}") from exc

    if doc.page_count == 0:
        raise ValueError("PDF contains no pages.")

    blocks = []
    try:
        for page_num, page in enumerate(doc):
            raw = page.get_text("rawdict")
            for block in raw["blocks"]:
                if block["type"] != 0:  # skip image blocks
                    continue
                for line in block["lines"]:
                    for span in line["spans"]:
                        text = span["text"].strip()
                        if not text:
                            continue
                        blocks.append({
                            "text": text,
                            "font_size": round(span["size"], 1),
                            "is_bold": bool(span["flags"] & 2**4),
                            "is_italic": bool(span["flags"] & 2**1),
                            "font_name": span["font"],
                            "origin_y": span["origin"][1],
                            "page": page_num,
                        })
    except Exception as exc:
        raise ValueError(f"Failed to parse PDF content: {exc}") from exc
    finally:
        doc.close()

    plain_text = "\n".join(b["text"] for b in blocks)

    if not plain_text.strip():
        raise ValueError(
            "No readable text found in the PDF. It may be image-based."
        )

    return {"plain_text": plain_text, "blocks": blocks}
