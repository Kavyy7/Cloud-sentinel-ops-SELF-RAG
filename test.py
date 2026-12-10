from src.config import get_settings
from src.self_rag import _llm, _text
from src.vectorstore import get_embeddings

settings = get_settings()

print(f"GEMINI_API_KEY: {'set' if settings.gemini_api_key else 'missing'}")
if not settings.gemini_api_key:
    raise RuntimeError("GEMINI_API_KEY is not configured")

vector = get_embeddings().embed_query("Gemini integration check.")
print(f"Embedding vector length: {len(vector)}")

reply = _text(_llm().invoke("Reply with a brief greeting."))
print(f"Chat reply: {reply}")