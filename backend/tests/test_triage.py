import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from fastapi.testclient import TestClient
from app.main import app
from app.sentiment import score_sentiment
from app.dedupe import dedupe_items
from app.parser import parse_text_block

client = TestClient(app)


def test_health_local_fallback():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"
    assert r.json()["mode"] == "local-fallback"


def test_analyze_end_to_end():
    text = "\n".join([
        "Aplikasi lambat banget saat loading",
        "Login sering error, gagal masuk terus",
        "Fitur export-nya bagus, cepat dan mudah",
        "Crash saat upload file besar, data saya hilang",
    ])
    r = client.post("/api/analyze", json={"text": text})
    assert r.status_code == 200
    data = r.json()
    assert data["total_items"] == 4
    assert data["clusters"], "clusters must not be empty"
    top = data["clusters"][0]
    assert top["priority_tier"] in ("P0", "P1", "P2", "P3")
    assert top["suggested_action"]
    assert top["keywords"]
    assert data["stats"]["total_items"] == 4
    labels = {c["label"] for c in data["clusters"]}
    assert "bug/error" in labels


def test_empty_input_rejected():
    r = client.post("/api/analyze", json={"text": "   "})
    assert r.status_code == 400


def test_sentiment_negation():
    label, _ = score_sentiment("Sudah tidak lambat lagi, mantap")
    assert label == "positive"
    label, _ = score_sentiment("Tidak bisa login, selalu gagal")
    assert label == "negative"


def test_dedupe_merges_near_duplicates():
    items = parse_text_block("Aplikasi lambat banget saat loading\nAplikasi lambat banget saat loading halaman\nFitur bagus")
    unique = dedupe_items(items)
    assert len(unique) == 2
    assert max(i.duplicate_count for i in unique) == 2


def test_csv_upload_and_exports():
    csv_bytes = b'text,source,created_at\n"Aplikasi lambat saat loading",play-store,2026-12-10\n"Login error terus",support,2026-12-11\n'
    r = client.post("/api/analyze/csv", files={"file": ("f.csv", csv_bytes, "text/csv")})
    assert r.status_code == 200
    result = r.json()
    assert result["total_items"] == 2
    assert result["stats"]["trend_by_date"]
    r2 = client.post("/api/export/csv", json=result)
    assert r2.status_code == 200 and "cluster" in r2.text
    r3 = client.post("/api/export/markdown", json=result)
    assert r3.status_code == 200 and "Laporan Triase" in r3.text
    r4 = client.post("/api/export/github-issues", json=result)
    assert r4.status_code == 200 and r4.json()["issues"]


def test_sample_endpoint():
    r = client.get("/api/sample")
    assert r.status_code == 200
    assert len(r.json()["text"].splitlines()) >= 20
