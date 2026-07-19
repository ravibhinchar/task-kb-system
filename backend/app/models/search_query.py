from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, func

from app.db.session import Base


class SearchQuery(Base):
    """Stores every search query for the 'most searched queries' analytics requirement."""
    __tablename__ = "search_queries"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    query_text = Column(String(500), nullable=False, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
