from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.db.init_db import init_db
from app.db.session import SessionLocal
from app.services.document_service import rebuild_index
from app.api.routes import auth, documents, tasks, search, analytics

app = FastAPI(
    title="AI-Powered Task & Knowledge Management System",
    description="Admin uploads documents & assigns tasks; users semantically search documents and complete tasks.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # MVP: relax for local dev; restrict in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(tasks.router)
app.include_router(search.router)
app.include_router(analytics.router)


@app.on_event("startup")
def on_startup():
    init_db()
    # Rebuild the in-memory FAISS index from whatever chunks are already in
    # MySQL, so semantic search works immediately after a server restart.
    db = SessionLocal()
    try:
        rebuild_index(db)
    finally:
        db.close()


@app.get("/")
def root():
    return {"status": "ok", "service": "AI-Powered Task & Knowledge Management System"}


@app.get("/health")
def health():
    return {"status": "healthy"}
