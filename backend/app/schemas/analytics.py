from pydantic import BaseModel


class SearchedQueryCount(BaseModel):
    query_text: str
    count: int


class AnalyticsResponse(BaseModel):
    total_tasks: int
    completed_tasks: int
    pending_tasks: int
    total_documents: int
    total_searches: int
    most_searched_queries: list[SearchedQueryCount]
