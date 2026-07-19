from sqlalchemy.orm import Session

from app.models.document_chunk import DocumentChunk
from app.models.document import Document
from app.models.search_query import SearchQuery
from app.services.embedding_service import embedding_service
from app.schemas.document import SearchResultItem


def semantic_search(db: Session, query: str, user_id: int | None, top_k: int = 5) -> list[SearchResultItem]:
    # Log every query for the "most searched queries" analytics requirement,
    # regardless of whether we currently have any documents indexed.
    db.add(SearchQuery(user_id=user_id, query_text=query))
    db.commit()

    hits = embedding_service.search(query, top_k=top_k)
    results: list[SearchResultItem] = []
    for vector_index, score in hits:
        chunk = db.query(DocumentChunk).filter(DocumentChunk.vector_index == vector_index).first()
        if not chunk:
            continue
        document = db.query(Document).filter(Document.id == chunk.document_id).first()
        if not document:
            continue
        results.append(SearchResultItem(
            document_id=document.id,
            filename=document.filename,
            chunk_text=chunk.chunk_text,
            score=round(score, 4),
        ))
    return results
