# Ingest API endpoint placeholder
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from bson import ObjectId
from app.core.database import get_db
from app.services.embeddings import embed_text, build_text

router = APIRouter(prefix="/ingest", tags=["ingest"])


class IngestRequest(BaseModel):
    contentId: str
    userId: str
    title: str
    description: str
    link: str = ""
    sourceType: str = "other"


@router.post("", status_code=200)
async def ingest_content(payload: IngestRequest):
    """
    Embed a content item and upsert the embedding into its MongoDB document.
    Called by Node after POST /api/mybrain or PUT /api/mybrain/:id.
    Acts as both create and update — upsert by contentId.
    """
    try:
        object_id = ObjectId(payload.contentId)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid contentId format.")

    # Build combined text and generate embedding
    text = build_text(payload.title, payload.description, payload.link)
    embedding = await embed_text(text)

    db = get_db()
    result = await db["contents"].update_one(
        {"_id": object_id},
        {"$set": {"embedding": embedding}},
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Content document not found in MongoDB.")

    return {
        "message": "Embedding upserted successfully.",
        "contentId": payload.contentId,
        "dimensions": len(embedding),
    }


@router.delete("/{content_id}", status_code=200)
async def delete_embedding(content_id: str):
    """
    Remove the embedding field from a content document.
    Called by Node after DELETE /api/mybrain/:id.
    Does not delete the document — Node handles that.
    """
    try:
        object_id = ObjectId(content_id)
    except Exception:
        raise HTTPException(status_code=400, detail="Invalid contentId format.")

    db = get_db()
    result = await db["contents"].update_one(
        {"_id": object_id},
        {"$unset": {"embedding": ""}},
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Content document not found.")

    return {"message": "Embedding removed successfully.", "contentId": content_id}