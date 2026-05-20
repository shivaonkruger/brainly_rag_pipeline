# vector_search, prompt builder, Gemini generation placeholder
import google.generativeai as genai
from app.core.database import get_db
from app.services.embeddings import embed_query
from app.core.config import get_settings

settings = get_settings()

GENERATION_MODEL = "gemini-1.5-flash"
TOP_K = 5


async def vector_search(question_embedding: list[float], user_id: str) -> list[dict]:
    """
    Run Atlas Vector Search on the contents collection,
    pre-filtered by userId so users only see their own content.
    """
    db = get_db()
    pipeline = [
        {
            "$vectorSearch": {
                "index": "content_vector_index",
                "path": "embedding",
                "queryVector": question_embedding,
                "numCandidates": TOP_K * 10,
                "limit": TOP_K,
                "filter": {"userId": user_id},
            }
        },
        {
            "$project": {
                "_id": 1,
                "title": 1,
                "description": 1,
                "link": 1,
                "sourceType": 1,
                "score": {"$meta": "vectorSearchScore"},
            }
        },
    ]
    cursor = db["contents"].aggregate(pipeline)
    results = []
    async for doc in cursor:
        doc["_id"] = str(doc["_id"])
        results.append(doc)
    return results


def build_prompt(question: str, chunks: list[dict]) -> str:
    """
    Build the LLM prompt using retrieved content chunks as context.
    """
    if not chunks:
        return f"""You are a helpful assistant for the Brainly second-brain app.
The user asked: "{question}"
Unfortunately, no relevant saved content was found in their knowledge base.
Tell them kindly that you couldn't find anything relevant and suggest they save more content."""

    context_parts = []
    for i, chunk in enumerate(chunks, 1):
        context_parts.append(
            f"[{i}] Title: {chunk['title']}\n"
            f"    Description: {chunk['description']}\n"
            f"    Source: {chunk.get('link', 'N/A')}\n"
            f"    Type: {chunk.get('sourceType', 'other')}"
        )

    context = "\n\n".join(context_parts)

    return f"""You are a helpful assistant for Brainly, a personal second-brain app.
You help users query and understand their saved content.

The user has saved the following relevant content in their knowledge base:

{context}

Based only on the above saved content, answer this question:
"{question}"

Rules:
- Be concise and direct.
- Reference specific saved items when relevant (use their titles).
- If the saved content doesn't fully answer the question, say so honestly.
- Do not make up information not present in the saved content.
"""


async def run_rag(question: str, user_id: str) -> dict:
    """
    Full RAG pipeline:
    1. Embed the question
    2. Vector search filtered by userId
    3. Build prompt with retrieved chunks
    4. Generate answer with Gemini
    5. Return answer + source references
    """
    # Step 1 — embed question
    question_embedding = await embed_query(question)

    # Step 2 — retrieve relevant chunks
    chunks = await vector_search(question_embedding, user_id)

    # Step 3 — build prompt
    prompt = build_prompt(question, chunks)

    # Step 4 — generate answer
    model = genai.GenerativeModel(GENERATION_MODEL)
    response = model.generate_content(prompt)
    answer = response.text

    # Step 5 — return answer + sources (without embeddings)
    sources = [
        {
            "id": chunk["_id"],
            "title": chunk["title"],
            "link": chunk.get("link", ""),
            "sourceType": chunk.get("sourceType", "other"),
            "score": round(chunk.get("score", 0), 4),
        }
        for chunk in chunks
    ]

    return {"answer": answer, "sources": sources}