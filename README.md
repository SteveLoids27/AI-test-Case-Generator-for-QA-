# AI-Powered QA Test Case Generator (MVP)

Generate QA test cases from UI screenshots using an LLM-powered analysis pipeline.

This MVP currently supports:
- screenshot upload (`png`, `jpg`, `jpeg`, `webp`)
- UI element + workflow analysis via LLM
- generated test cases (functional/negative/edge/accessibility)
- CSV report download (spreadsheet-friendly)

## Tech Stack

- Frontend: `Next.js` + `Tailwind CSS` + `Axios`
- Backend: `FastAPI`
- LLM Provider (current): `Groq` (OpenAI-compatible API client)
- Storage (MVP): local filesystem (`uploads/`, `exports/`)
- Database: optional (not required for current MVP run)

## Project Structure

```text
.
├── backend/
│   ├── app/
│   │   ├── config.py
│   │   ├── main.py
│   │   └── services/openai_mvp.py
│   └── requirements.txt
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   └── page.tsx
│   ├── package.json
│   └── ...
├── uploads/
├── exports/
├── .env.example
└── README.md
```

## Prerequisites

- Python `3.9+`
- Node.js `18+` and npm
- A valid Groq API key (or OpenAI key if you switch provider)

## Environment Setup

1. Copy env template:

```bash
cp .env.example .env
```

2. Update `.env` minimum values:

```env
GROQ_API_KEY=your_groq_key_here
LLM_PROVIDER=groq
NEXT_PUBLIC_API_URL=http://localhost:8000
```

`OPENAI_API_KEY` can remain empty when using Groq.

## Run the App

### 1) Start backend

```bash
cd "/Users/admin/Desktop/QA Test Agent"
python3 -m venv .venv
source .venv/bin/activate
pip install -r backend/requirements.txt
cd backend
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

Backend health check:
- [http://localhost:8000/health](http://localhost:8000/health)

### 2) Start frontend

In a new terminal:

```bash
cd "/Users/admin/Desktop/QA Test Agent/frontend"
npm install
npm run dev
```

Frontend URL:
- [http://localhost:3000](http://localhost:3000)

## How to Use

1. Upload a screenshot from the UI.
2. Click **Analyze with LLM**.
3. Review:
   - UI elements
   - Workflows
   - Test case table
4. Click **Download Report** to export CSV.

## API Endpoints (MVP)

- `GET /health`  
  Service health status.

- `POST /upload`  
  Uploads screenshot and returns `upload_id`.

- `POST /analyze`  
  Input: `{"upload_id":"..."}`  
  Runs vision + test generation and returns structured result.

- `GET /export/csv/{upload_id}`  
  Downloads CSV report for analyzed upload.

## Notes / Limitations

- Current persistence is in-memory for analysis result mapping.  
  Restarting backend clears runtime analysis cache.
- Database integration is intentionally postponed for MVP stability.
- Model availability can change; update `VISION_MODEL` / `TEXT_MODEL` in `.env` if provider deprecates models.

## Security

- Do **not** commit `.env`.
- Rotate API keys if exposed in logs or chat.

## Next Suggested Enhancements

- Add persistent storage (PostgreSQL/Supabase)
- Add JSON export endpoint
- Add one-click upload+analyze flow
- Add model error normalization (quota/deprecated model friendly messages)
