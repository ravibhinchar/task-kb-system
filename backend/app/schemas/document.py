from datetime import datetime
from pydantic import BaseModel


class DocumentOut(BaseModel):
    id: int
    filename: str
    file_type: str
    uploaded_by: int
    uploaded_at: datetime
    chunk_count: int

    class Config:
        from_attributes = True


class SearchResultItem(BaseModel):
    document_id: int
    filename: str
    chunk_text: str
    score: float


class SearchResponse(BaseModel):
    query: str
    results: list[SearchResultItem]
