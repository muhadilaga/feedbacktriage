import os, uuid
from datetime import datetime, timezone
from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from .schemas import AnalyzeRequest, TriageResult
from .parser import parse_text_block, parse_csv
from .clustering import cluster_items
from .priority import rank_clusters
from .fireworks_client import mode, summarize_cluster
from .export_github import cluster_to_issue

app = FastAPI(title="FeedbackTriage")
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])
MAX_ROWS = int(os.getenv("MAX_ROWS", "500"))

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": mode(), "models": {"llm": os.getenv("FIREWORKS_LLM_MODEL", ""), "embedding": os.getenv("FIREWORKS_EMBEDDING_MODEL", "")}}

async def _triage(items) -> TriageResult:
    clusters = rank_clusters(cluster_items(items))
    if mode() == "fireworks":
        by_id = {i.id: i for i in items}
        for c in clusters:
            s = await summarize_cluster([by_id[i].text for i in c.item_ids if i in by_id])
            if s:
                c.summary = s
    return TriageResult(analysis_id=str(uuid.uuid4())[:12], created_at=datetime.now(timezone.utc).isoformat(), mode=mode(), total_items=len(items), clusters=clusters, items=items)

@app.post("/api/analyze", response_model=TriageResult)
async def analyze(req: AnalyzeRequest):
    items = req.items or parse_text_block(req.text, MAX_ROWS)
    return await _triage(items)

@app.post("/api/analyze/csv", response_model=TriageResult)
async def analyze_csv(file: UploadFile = File(...)):
    return await _triage(parse_csv(await file.read(), MAX_ROWS))

@app.post("/api/export/github-issues")
def export_issues(result: TriageResult):
    return {"issues": [cluster_to_issue(c) for c in result.clusters]}
