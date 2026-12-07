from openai import OpenAI
from anthropic import Anthropic
from google import genai

from app.config import settings


def resolve_provider(requested: str | None = None) -> str:
    pref = (requested or settings.LLM_PROVIDER or "").lower()
    if pref == "gemini" and settings.GEMINI_API_KEY:
        return "gemini"
    if pref == "openai" and settings.OPENAI_API_KEY:
        return "openai"
    if pref == "claude" and settings.ANTHROPIC_API_KEY:
        return "claude"
    if pref == "demo":
        return "demo"

    if settings.GEMINI_API_KEY:
        return "gemini"
    if settings.OPENAI_API_KEY:
        return "openai"
    if settings.ANTHROPIC_API_KEY:
        return "claude"
    return "demo"


def run_ai_analysis(
    content: str,
    instruction: str,
    requested_provider: str | None = None,
) -> tuple[str, str]:
    provider = resolve_provider(requested_provider)
    prompt = f"Instruksi:\n{instruction}\n\nData:\n{content}"

    if provider == "gemini":
        client = genai.Client(api_key=settings.GEMINI_API_KEY)
        resp = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt,
        )
        return (resp.text or "").strip(), "gemini"

    if provider == "openai":
        client = OpenAI(api_key=settings.OPENAI_API_KEY)
        resp = client.chat.completions.create(
            model="gpt-4o-mini",
            temperature=0.2,
            messages=[
                {
                    "role": "system",
                    "content": "You are a concise business data analyst and automation assistant.",
                },
                {"role": "user", "content": prompt},
            ],
        )
        return (resp.choices[0].message.content or "").strip(), "openai"

    if provider == "claude":
        client = Anthropic(api_key=settings.ANTHROPIC_API_KEY)
        resp = client.messages.create(
            model="claude-3-5-haiku-latest",
            max_tokens=800,
            temperature=0.2,
            system="You are a concise business data analyst and automation assistant.",
            messages=[{"role": "user", "content": prompt}],
        )
        text = "".join(
            block.text for block in resp.content if getattr(block, "type", "") == "text"
        )
        return text.strip(), "claude"

    # Mode demo lokal jika API key belum diisi
    preview = content[:240].replace("\n", " ")
    return (
        f"[Demo Mode - No API Key] Received {len(content)} chars for instruction: "
        f"'{instruction}'. Preview: {preview}...",
        "demo",
    )
