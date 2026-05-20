from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.core.config import get_settings
from app.core.database import close_db
from app.api.ingest import router as ingest_router
from app.api.query import router as query_router

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    print(f"Brainly RAG server starting on port {settings.port}")
    yield
    # Shutdown
    await close_db()
    print("MongoDB connection closed.")


app = FastAPI(
    title="Brainly RAG Server",
    description="FastAPI server for the Brainly RAG pipeline — embedding ingestion and knowledge base querying.",
    version="1.0.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ingest_router)
app.include_router(query_router)


@app.get("/health")
async def health():
    return {"status": "ok", "service": "brainly-rag"}