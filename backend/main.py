import io
import logging
from typing import Any, Optional

import uvicorn
from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel

from resume_parser import parse_resume
from job_scraper import scrape_job
from llm import get_tailored_resume
from pdf_export import generate_pdf

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s — %(message)s",
)
logger = logging.getLogger("resume_tailor")

app = FastAPI(
    title="Resume Tailor API",
    description="Tailor a resume to a job posting using an LLM.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ExportPdfRequest(BaseModel):
    text: str
    style_blocks: list[Any] | None = None


@app.get("/api/health")
async def health_check():
    """Return service status and whether Ollama is reachable."""
    import httpx

    ollama_available = False
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            resp = await client.get("http://localhost:11434/api/tags")
            ollama_available = resp.status_code == 200
    except Exception:
        ollama_available = False

    return {"status": "ok", "ollama_available": ollama_available}


@app.post("/api/tailor")
async def tailor_resume(
    resume_file: UploadFile = File(..., description="PDF resume file"),
    provider: str = Form(..., description="LLM provider: ollama | claude | openai"),
    job_url: Optional[str] = Form(None, description="URL of the job posting"),
    job_text: Optional[str] = Form(None, description="Pasted job posting text"),
    api_key: Optional[str] = Form(None, description="API key (required for claude/openai)"),
    model: Optional[str] = Form(None, description="Override the default model name"),
):
    valid_providers = {"ollama", "claude", "openai"}
    if provider.strip().lower() not in valid_providers:
        raise HTTPException(
            status_code=422,
            detail=f"Invalid provider '{provider}'. Must be one of: {sorted(valid_providers)}",
        )

    if not job_url and not job_text:
        raise HTTPException(
            status_code=422,
            detail="Provide at least one of 'job_url' or 'job_text'.",
        )

    filename = resume_file.filename or ""
    if not filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=422, detail="resume_file must be a PDF.")

    logger.info("Parsing uploaded resume: %s", resume_file.filename)
    try:
        file_bytes = await resume_file.read()
        parsed = parse_resume(file_bytes)
        resume_text = parsed["plain_text"]
        style_blocks = parsed["blocks"]
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except Exception as exc:
        logger.exception("Unexpected error parsing resume.")
        raise HTTPException(status_code=500, detail=f"Failed to parse resume: {exc}")

    resolved_job_text = ""

    if job_url and job_url.strip():
        logger.info("Scraping job posting from URL: %s", job_url)
        resolved_job_text = scrape_job(job_url.strip())
        if not resolved_job_text:
            logger.warning("Scraping returned no text for URL: %s", job_url)

    if job_text and job_text.strip():
        if resolved_job_text:
            resolved_job_text = resolved_job_text + "\n\n" + job_text.strip()
        else:
            resolved_job_text = job_text.strip()

    if not resolved_job_text.strip():
        raise HTTPException(
            status_code=422,
            detail=(
                "Could not obtain job posting text. "
                "The URL may be inaccessible. Please paste the job text directly."
            ),
        )

    logger.info("Calling LLM provider='%s' model='%s'", provider, model or "(default)")
    try:
        tailored = get_tailored_resume(
            resume_text=resume_text,
            job_text=resolved_job_text,
            provider=provider.strip().lower(),
            api_key=api_key,
            model=model,
        )
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc))
    except RuntimeError as exc:
        raise HTTPException(status_code=502, detail=str(exc))
    except Exception as exc:
        logger.exception("Unexpected LLM error.")
        raise HTTPException(status_code=500, detail=f"LLM call failed: {exc}")

    logger.info("Tailoring complete. Response length: %d chars", len(tailored))
    return {"tailored_resume": tailored, "style_blocks": style_blocks}


@app.post("/api/export-pdf")
async def export_pdf(request: ExportPdfRequest):
    if not request.text or not request.text.strip():
        raise HTTPException(status_code=422, detail="'text' field must not be empty.")

    logger.info("Generating PDF export (%d chars).", len(request.text))
    try:
        pdf_bytes = generate_pdf(request.text, request.style_blocks)
    except Exception as exc:
        logger.exception("PDF generation failed.")
        raise HTTPException(status_code=500, detail=f"PDF generation failed: {exc}")

    return StreamingResponse(
        io.BytesIO(pdf_bytes),
        media_type="application/pdf",
        headers={"Content-Disposition": 'attachment; filename="tailored_resume.pdf"'},
    )


if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
