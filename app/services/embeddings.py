# Gemini embedding helpers placeholder
import google.generativeai as genai
from app.core.config import get_settings

settings = get_settings()

genai.configure(api_key=settings.gemini_api_key)

EMBEDDING_MODEL = "models/gemini-embedding-2"
EMBEDDING_DIMENSIONS = 768


def build_text(title: str, description: str, link: str = "") -> str:
    """
    Combine content fields into a single string for embedding.
    Title is weighted more by repeating it.
    """
    parts = [f"Title: {title}", f"Title: {title}", f"Description: {description}"]
    if link:
        parts.append(f"Source: {link}")
    return "\n".join(parts)


async def embed_text(text: str) -> list[float]:
    """
    Generate an embedding vector for the given text using Gemini text-embedding-004.
    Returns a list of 768 floats.
    """
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=text,
        task_type="retrieval_document",
    )
    return result["embedding"]


async def embed_query(question: str) -> list[float]:
    """
    Generate an embedding vector for a user query.
    Uses retrieval_query task type for better query-document matching.
    """
    result = genai.embed_content(
        model=EMBEDDING_MODEL,
        content=question,
        task_type="retrieval_query",
    )
    return result["embedding"]