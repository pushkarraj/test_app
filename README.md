# test_app

Multi-service GenAI stack: `streamlit` (UI, :3000) → `api` (gateway, :8000) → `orchestrator` (LangGraph, :8001) → `vectordb` (Chroma, :8002, local only).

**Local:** `cp .env.example .env`, fill in `GEMINI_API_KEY`, then `docker compose up --build` and open http://localhost:3000.

**Deploy:** push to `main` → [.github/workflows/deploy.yaml](.github/workflows/deploy.yaml) builds all three images and deploys them to Cloud Run (orchestrator private, api + UI public).
