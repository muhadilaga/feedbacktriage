# FeedbackTriage

Alat triage feedback pengguna untuk tim kecil: tempel atau unggah feedback, lalu FeedbackTriage mengelompokkannya per tema, membaca sentimen, memberi skor prioritas, dan mengekspornya menjadi draf GitHub Issues — jadi tim langsung tahu masalah mana yang dibereskan duluan. Dibangun untuk Fireworks Ultra-fast Buildathon (Des 2026) dengan model open-weight Fireworks; tanpa API key, backend berjalan dalam mode local-fallback (clustering kata kunci + leksikon sentimen ID/EN) sehingga demo tetap jalan.

## Menjalankan backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isi FIREWORKS_API_KEY + model bila ada
uvicorn app.main:app --reload --port 8000
# cek: curl http://localhost:8000/api/health
```

## Menjalankan frontend

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

## Endpoint

- `GET /api/health` — status + mode (fireworks / local-fallback)
- `POST /api/analyze` — body `{"text": "satu feedback per baris"}` → TriageResult
- `POST /api/analyze/csv` — upload CSV (kolom text/feedback/comment)
- `POST /api/export/github-issues` — TriageResult → draf issue GitHub
