"""API layer — the receptionist. Validates the request and forwards it to the
orchestrator by SERVICE NAME (Docker DNS), never localhost. It does not 'think'."""
import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel

ORCHESTRATOR_URL = os.getenv("ORCHESTRATOR_URL", "http://orchestrator:8001")

app = FastAPI(title="Modular GenAI — API Gateway")


class Query(BaseModel):
    user_input: str


def _auth_headers() -> dict:
    """A private Cloud Run orchestrator needs an OIDC token whose audience == its URL.
    Locally (http://orchestrator:8001) no token is needed, so we send none."""
    if ORCHESTRATOR_URL.startswith("https://"):
        from google.oauth2 import id_token
        from google.auth.transport.requests import Request
        token = id_token.fetch_id_token(Request(), ORCHESTRATOR_URL)  # audience == URL
        return {"Authorization": f"Bearer {token}"}
    return {}


@app.get("/")
def root() -> dict:
    return {"service": "api", "orchestrator": ORCHESTRATOR_URL,
            "try": 'POST /chat  {"user_input": "..."}'}


@app.get("/health")
def health() -> dict:
    try:
        r = requests.get(f"{ORCHESTRATOR_URL}/health", headers=_auth_headers(), timeout=3)
        return {"api": "ok", "orchestrator": r.json()}
    except requests.RequestException as e:
        return {"api": "ok", "orchestrator": f"unreachable: {e}"}


@app.post("/chat")
def chat(q: Query) -> dict:
    r = requests.post(f"{ORCHESTRATOR_URL}/generate", json=q.model_dump(),
                      headers=_auth_headers(), timeout=60)
    return r.json()
