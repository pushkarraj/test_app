"""Orchestration layer — the brain. The Part 3 LangGraph workflow, exposed as a
service. It owns the flow (retrieve? call model?); the API just forwards to it."""
import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from typing_extensions import TypedDict

VECTORDB_URL = os.getenv("VECTORDB_URL", "http://vectordb:8000")


# --- the workflow from Part 3 (unchanged) ---
class GraphState(TypedDict):
    user_input: str
    response: str


def call_llm(state: GraphState) -> GraphState:
    """One node: take the input off the clipboard, get an answer, write it back."""
    llm = ChatGoogleGenerativeAI(
        model=os.getenv("MODEL_NAME"),
        google_api_key=os.getenv("GEMINI_API_KEY"),
        temperature=0.2,
    )
    result = llm.invoke(state["user_input"])
    # .text, not .content: Gemini 2.5+ returns content as a list of blocks
    return {"user_input": state["user_input"], "response": result.text}


workflow = StateGraph(GraphState)
workflow.add_node("llm_node", call_llm)
workflow.add_edge(START, "llm_node")
workflow.add_edge("llm_node", END)
graph = workflow.compile()   # compiled ONCE at startup, not per request

app = FastAPI(title="Modular GenAI — Orchestrator (LangGraph)")


class Query(BaseModel):
    user_input: str


@app.get("/health")
def health() -> dict:
    """Proves the second network hop works: orchestrator -> vectordb by service name."""
    try:
        r = requests.get(f"{VECTORDB_URL}/api/v2/heartbeat", timeout=2)
        vectordb = "ok" if r.ok else f"status {r.status_code}"
    except requests.RequestException:
        vectordb = "unreachable"
    return {"service": "orchestrator", "vectordb": vectordb}


@app.post("/generate")
def generate(q: Query) -> dict:
    if not os.getenv("GEMINI_API_KEY"):
        return {"error": "GEMINI_API_KEY not set — copy .env.example to .env and add your key"}
    result = graph.invoke({"user_input": q.user_input})
    return {"response": result["response"]}
