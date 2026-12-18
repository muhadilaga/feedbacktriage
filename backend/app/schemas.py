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
    duplicate_count: int = 1


class Cluster(BaseModel):
    id: str
    label: str
    summary: str
    item_ids: list[str] = Field(default_factory=list)
    count: int = 0
    sentiment_breakdown: dict[str, int] = Field(default_factory=dict)
    priority_score: float = 0.0
    priority_tier: str = "P3"
    priority_reason: str = ""
    suggested_action: str = ""
    keywords: list[str] = Field(default_factory=list)
    sample_quotes: list[str] = Field(default_factory=list)


class TriageStats(BaseModel):
    total_items: int = 0
    unique_items: int = 0
    duplicates_merged: int = 0
    sentiment_distribution: dict[str, int] = Field(default_factory=dict)
    language_distribution: dict[str, int] = Field(default_factory=dict)
    negative_ratio: float = 0.0
    top_cluster_label: Optional[str] = None
    top_cluster_priority: float = 0.0
    urgent_clusters: int = 0
    trend_by_date: dict[str, int] = Field(default_factory=dict)


class TriageResult(BaseModel):
    analysis_id: str
    created_at: str
    mode: str
    total_items: int
    clusters: list[Cluster] = Field(default_factory=list)
    items: list[FeedbackItem] = Field(default_factory=list)
    stats: Optional[TriageStats] = None


class AnalyzeRequest(BaseModel):
    text: str = ""
    items: list[FeedbackItem] = Field(default_factory=list)
