# FeedbackTriage

Alat triage feedback pengguna untuk tim kecil: tempel atau unggah feedback, lalu FeedbackTriage mengelompokkannya per tema, membaca sentimen (Indonesia/Inggris), memberi skor + tier prioritas (P0–P3) beserta aksi saran, dan mengekspornya menjadi draf GitHub Issues, CSV, atau laporan Markdown — jadi tim langsung tahu masalah mana yang dibereskan duluan.

Dibangun untuk Fireworks Ultra-fast Buildathon (Des 2026). Dengan API key Fireworks, ringkasan cluster dan aksi saran dihasilkan model open-weight Fireworks (mode `fireworks`); tanpa key, backend berjalan dalam mode `local-fallback` (clustering kata kunci + leksikon sentimen ID/EN dengan penanganan negasi) sehingga demo tetap jalan penuh.

## Fitur

- Input: tempel teks (satu feedback per baris) atau unggah CSV (kolom `text`/`feedback`/`comment`, opsional `source` + `created_at`). Data contoh 30 item ID/EN tersedia lewat tombol "Muat data contoh" dan `samples/feedback-sample.csv`.
- Deduplikasi: feedback identik/mirip (Jaccard ≥ 0,8) digabung, hitungan duplikat tetap menyumbang sinyal volume.
- Klasifikasi tema: bug/error, performance, pricing, ux/usability, feature request, account/login, data/sync.
- Sentimen ID/EN dengan negasi ("tidak lambat" → positif, "tidak bisa login" → negatif).
- Prioritas: skor 0–100 dari volume + rasio negatif + severity (kritis/tinggi), dipetakan ke tier P0–P3, lengkap dengan alasan dan aksi saran per cluster.
- Ringkasan cluster: ekstraktif lokal (kata kunci + nada sentimen) atau hasil model Fireworks bila key terpasang.
- Statistik: total/unik/duplikat, distribusi sentimen + bahasa, rasio negatif, tren per tanggal (bila `created_at` ada).
- Ekspor: draf GitHub Issues (JSON), CSV hasil triase, laporan Markdown.
- UI: kartu statistik, bar sentimen, filter tier + pencarian cluster, daftar item per cluster yang bisa dibuka.

## Menjalankan backend

```bash
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # isi FIREWORKS_API_KEY + FIREWORKS_LLM_MODEL bila ada
uvicorn app.main:app --reload --port 8000
# cek: curl http://localhost:8000/api/health
```

Tes backend:

```bash
cd backend && .venv/bin/python -m pytest tests -q
```

## Menjalankan frontend

```bash
cd frontend
npm install
npm run dev   # http://localhost:3000
```

## Endpoint

- `GET /api/health` — status + mode (fireworks / local-fallback)
- `GET /api/sample` — teks data contoh
- `POST /api/analyze` — body `{"text": "satu feedback per baris"}` → TriageResult
- `POST /api/analyze/csv` — upload CSV → TriageResult
- `POST /api/export/github-issues` — TriageResult → draf issue GitHub
- `POST /api/export/csv` — TriageResult → file CSV
- `POST /api/export/markdown` — TriageResult → laporan Markdown

## Arsitektur

- Backend FastAPI (`backend/app/`): parser → dedupe → sentimen → clustering → prioritas → statistik → ekspor. Klien Fireworks (`fireworks_client.py`) mengganti ringkasan + aksi saran bila `FIREWORKS_API_KEY` dan `FIREWORKS_LLM_MODEL` terisi; kegagalan API jatuh kembali ke ringkasan lokal.
- Frontend Next.js (`frontend/app/`): halaman tunggal dengan panel input, kartu statistik, dan papan cluster.
