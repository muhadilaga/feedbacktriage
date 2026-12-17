import csv, io, uuid
from .schemas import FeedbackItem
from .sentiment import score_sentiment, detect_language

def parse_text_block(text: str, max_rows: int = 500) -> list[FeedbackItem]:
    items = []
    for line in [l.strip() for l in text.splitlines() if l.strip()][:max_rows]:
        label, score = score_sentiment(line)
        items.append(FeedbackItem(id=str(uuid.uuid4())[:8], text=line, source="paste", language=detect_language(line), sentiment=label, sentiment_score=score))
    return items

def parse_csv(content: bytes, max_rows: int = 500) -> list[FeedbackItem]:
    reader = csv.DictReader(io.StringIO(content.decode("utf-8", errors="ignore")))
    items = []
    for row in list(reader)[:max_rows]:
        text = (row.get("text") or row.get("feedback") or row.get("comment") or "").strip()
        if not text:
            continue
        label, score = score_sentiment(text)
        items.append(FeedbackItem(id=str(uuid.uuid4())[:8], text=text, source=row.get("source") or "csv", created_at=row.get("created_at"), language=detect_language(text), sentiment=label, sentiment_score=score))
    return items
