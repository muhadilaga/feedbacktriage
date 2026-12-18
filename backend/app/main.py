import os, uuid
from datetime import datetime, timezone
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import PlainTextResponse
from .schemas import AnalyzeRequest, TriageResult
from .parser import parse_text_block, parse_csv
from .clustering import cluster_items
from .priority import rank_clusters
from .dedupe import dedupe_items
from .stats import compute_stats
from .fireworks_client import mode, summarize_cluster, suggest_action
from .export_github import cluster_to_issue
from .export_report import result_to_csv, result_to_markdown
from .sample_data import SAMPLE_TEXT

app = FastAPI(title="FeedbackTriage")
origins = [o.strip() for o in os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",") if o.strip()]
app.add_middleware(CORSMiddleware, allow_origins=origins, allow_methods=["*"], allow_headers=["*"])
MAX_ROWS = int(os.getenv("MAX_ROWS", "500"))
MAX_TEXT_CHARS = int(os.getenv("MAX_TEXT_CHARS", "200000"))

@app.get("/api/health")
def health():
    return {"status": "ok", "mode": mode(), "models": {"llm": os.getenv("FIREWORKS_LLM_MODEL", ""), "embedding": os.getenv("FIREWORKS_EMBEDDING_MODEL", "")}}

@app.get("/api/sample")
def sample():
    return {"text": SAMPLE_TEXT}

async def _triage(raw_items) -> TriageResult:
    if not raw_items:
        raise HTTPException(status_code=400, detail="Tidak ada feedback yang bisa dianalisis. Tempel minimal satu baris feedback atau unggah CSV dengan kolom text/feedback/comment.")
    items = dedupe_items(raw_items)
    clusters = rank_clusters(cluster_items(items))
    if mode() == "fireworks":
        by_id = {i.id: i for i in items}
        for c in clusters:
            texts = [by_id[i].text for i in c.item_ids if i in by_id]
            s = await summarize_cluster(texts)
            if s:
                c.summary = s
            a = await suggest_action(c.label, texts)
            if a:
                c.suggested_action = a
    stats = compute_stats(raw_items, items, clusters)
    return TriageResult(analysis_id=str(uuid.uuid4())[:12], created_at=datetime.now(timezone.utc).isoformat(), mode=mode(), total_items=len(raw_items), clusters=clusters, items=items, stats=stats)

@app.post("/api/analyze", response_model=TriageResult)
async def analyze(req: AnalyzeRequest):
    if len(req.text) > MAX_TEXT_CHARS:
        raise HTTPException(status_code=413, detail=f"Teks melebihi batas {MAX_TEXT_CHARS} karakter.")
    items = req.items or parse_text_block(req.text, MAX_ROWS)
    return await _triage(items)

@app.post("/api/analyze/csv", response_model=TriageResult)
async def analyze_csv(file: UploadFile = File(...)):
    return await _triage(parse_csv(await file.read(), MAX_ROWS))

@app.post("/api/export/github-issues")
def export_issues(result: TriageResult):
    return {"issues": [cluster_to_issue(c) for c in result.clusters]}

@app.post("/api/export/csv", response_class=PlainTextResponse)
def export_csv(result: TriageResult):
    return PlainTextResponse(result_to_csv(result), media_type="text/csv", headers={"Content-Disposition": "attachment; filename=feedbacktriage.csv"})

@app.post("/api/export/markdown", response_class=PlainTextResponse)
def export_markdown(result: TriageResult):
    return PlainTextResponse(result_to_markdown(result), media_type="text/markdown", headers={"Content-Disposition": "attachment; filename=feedbacktriage-report.md"})
