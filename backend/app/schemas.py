from pydantic import BaseModel, Field
from typing import Optional

class FeedbackItem(BaseModel):
    id: str
    text: str
    source: Optional[str] = None
    created_at: Optional[str] = None
    language: Optional[str] = None
    sentiment: Optional[str] = None
    sentiment_score: Optional[float] = None

class Cluster(BaseModel):
    id: str
    label: str
    summary: str
    item_ids: list[str] = Field(default_factory=list)
    count: int = 0
    sentiment_breakdown: dict[str, int] = Field(default_factory=dict)
    priority_score: float = 0.0
    priority_reason: str = ""
    sample_quotes: list[str] = Field(default_factory=list)

class TriageResult(BaseModel):
    analysis_id: str
    created_at: str
    mode: str
    total_items: int
    clusters: list[Cluster] = Field(default_factory=list)
    items: list[FeedbackItem] = Field(default_factory=list)

class AnalyzeRequest(BaseModel):
    text: str = ""
    items: list[FeedbackItem] = Field(default_factory=list)
