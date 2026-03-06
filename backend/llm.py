import re

import ollama as ollama_client
import anthropic
import openai

PROMPT_TEMPLATE = """\
You are a professional resume writer. Tailor the resume below to the job posting.

Rules:
- Return ONLY the tailored resume text. No preamble, no notes, no commentary.
- Do NOT start with phrases like "Here is", "Below is", "Certainly", etc.
- Keep all factual content accurate — never fabricate experience or skills.
- Mirror keywords and phrases from the job posting naturally.
- Preserve the exact same sections, order, and structure as the original resume.
- Maintain the same line and paragraph structure as the original.

RESUME:
{resume_text}

JOB POSTING:
{job_text}
"""

DEFAULT_MODELS = {
    "ollama": "qwen2.5:14b",
    "claude": "claude-sonnet-4-6",
    "openai": "gpt-4o",
}


def _strip_model_notes(text: str) -> str:
    """Remove common LLM preamble and postamble patterns."""
    # Strip leading preamble lines
    preamble_patterns = [
        r"^(here is|here's|below is|certainly[,!]?|sure[,!]?|of course[,!]?|absolutely[,!]?).*\n?",
        r"^(tailored resume|revised resume|updated resume)[:\s]*\n?",
        r"^\*{1,3}[^*]+\*{1,3}\s*\n",  # **Title** lines
        r"^---+\s*\n",
    ]
    for pattern in preamble_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE | re.MULTILINE)

    # Strip trailing notes
    postamble_patterns = [
        r"\n(note:|please note:|i (have|'ve) (tailored|updated|revised|modified)).*$",
        r"\n(this (resume|version)|the (above|following)).*$",
        r"\n---+\s*$",
    ]
    for pattern in postamble_patterns:
        text = re.sub(pattern, "", text, flags=re.IGNORECASE | re.DOTALL)

    return text.strip()


def get_tailored_resume(
    resume_text: str,
    job_text: str,
    provider: str,
    api_key: str = None,
    model: str = None,
) -> str:
    """
    Send the resume and job posting to the chosen LLM provider and
    return the tailored resume text.

    Supported providers: "ollama", "claude", "openai"
    """
    provider = provider.strip().lower()

    if provider not in DEFAULT_MODELS:
        raise ValueError(
            f"Unknown provider '{provider}'. "
            f"Supported providers: {list(DEFAULT_MODELS.keys())}"
        )

    resolved_model = model.strip() if model and model.strip() else DEFAULT_MODELS[provider]
    prompt = PROMPT_TEMPLATE.format(resume_text=resume_text, job_text=job_text)

    if provider == "ollama":
        return _call_ollama(prompt, resolved_model)
    elif provider == "claude":
        if not api_key:
            raise ValueError("api_key is required for the 'claude' provider.")
        return _call_claude(prompt, resolved_model, api_key)
    elif provider == "openai":
        if not api_key:
            raise ValueError("api_key is required for the 'openai' provider.")
        return _call_openai(prompt, resolved_model, api_key)


def _call_ollama(prompt: str, model: str) -> str:
    try:
        response = ollama_client.chat(
            model=model,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = response["message"]["content"].strip()
        return _strip_model_notes(raw)
    except Exception as exc:
        raise RuntimeError(f"Ollama call failed: {exc}") from exc


def _call_claude(prompt: str, model: str, api_key: str) -> str:
    try:
        client = anthropic.Anthropic(api_key=api_key)
        message = client.messages.create(
            model=model,
            max_tokens=4096,
            messages=[{"role": "user", "content": prompt}],
        )
        raw = message.content[0].text.strip()
        return _strip_model_notes(raw)
    except anthropic.AuthenticationError as exc:
        raise ValueError("Invalid Anthropic API key.") from exc
    except anthropic.RateLimitError as exc:
        raise RuntimeError("Anthropic rate limit reached. Please try again later.") from exc
    except Exception as exc:
        raise RuntimeError(f"Claude call failed: {exc}") from exc


def _call_openai(prompt: str, model: str, api_key: str) -> str:
    try:
        client = openai.OpenAI(api_key=api_key)
        response = client.chat.completions.create(
            model=model,
            messages=[{"role": "user", "content": prompt}],
            max_tokens=4096,
        )
        raw = response.choices[0].message.content.strip()
        return _strip_model_notes(raw)
    except openai.AuthenticationError as exc:
        raise ValueError("Invalid OpenAI API key.") from exc
    except openai.RateLimitError as exc:
        raise RuntimeError("OpenAI rate limit reached. Please try again later.") from exc
    except Exception as exc:
        raise RuntimeError(f"OpenAI call failed: {exc}") from exc
