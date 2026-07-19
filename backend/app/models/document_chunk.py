from sqlalchemy import Column, Integer, Text, ForeignKey
from sqlalchemy.orm import relationship

from app.db.session import Base


class DocumentChunk(Base):
    """
    A chunk of a document's text. Each chunk maps 1:1 to a row position
    in the FAISS vector index (vector_index) so search results can be
    resolved back to source document + text.
    """
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id"), nullable=False)
    chunk_text = Column(Text, nullable=False)
    vector_index = Column(Integer, nullable=False, unique=True)  # position in FAISS index

    document = relationship("Document", back_populates="chunks")
