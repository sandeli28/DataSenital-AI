from app.config import get_settings


def groq_available() -> bool:
    return bool(get_settings().groq_api_key)


def groq_chat(prompt: str) -> str:
    settings = get_settings()
    if not settings.groq_api_key:
        raise RuntimeError("GROQ_API_KEY is not configured")
    try:
        from langchain_groq import ChatGroq
        model = ChatGroq(api_key=settings.groq_api_key, model=settings.groq_model, temperature=0)
        response = model.invoke(prompt)
        return str(response.content)
    except Exception as exc:
        raise RuntimeError(f"Groq investigation unavailable: {type(exc).__name__}") from exc
