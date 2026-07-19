from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.task import Task, TaskStatus
from app.models.document import Document
from app.models.search_query import SearchQuery
from app.schemas.analytics import AnalyticsResponse, SearchedQueryCount


def get_analytics(db: Session, top_n_queries: int = 5) -> AnalyticsResponse:
    total_tasks = db.query(func.count(Task.id)).scalar() or 0
    completed_tasks = db.query(func.count(Task.id)).filter(Task.status == TaskStatus.completed).scalar() or 0
    pending_tasks = total_tasks - completed_tasks
    total_documents = db.query(func.count(Document.id)).scalar() or 0
    total_searches = db.query(func.count(SearchQuery.id)).scalar() or 0

    top_queries_rows = (
        db.query(SearchQuery.query_text, func.count(SearchQuery.id).label("count"))
        .group_by(SearchQuery.query_text)
        .order_by(func.count(SearchQuery.id).desc())
        .limit(top_n_queries)
        .all()
    )
    most_searched = [SearchedQueryCount(query_text=row[0], count=row[1]) for row in top_queries_rows]

    return AnalyticsResponse(
        total_tasks=total_tasks,
        completed_tasks=completed_tasks,
        pending_tasks=pending_tasks,
        total_documents=total_documents,
        total_searches=total_searches,
        most_searched_queries=most_searched,
    )
