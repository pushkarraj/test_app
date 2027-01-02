import os
import requests
from fastapi import FastAPI
from pydantic import BaseModel
from langgraph.graph import StateGraph, START, END
from langchain_google_genai import ChatGoogleGenerativeAI
from typing_extensions import TypedDict

VECTORDB_URL = os.getenv("VECTORDB_URL","http://vectordb:8000")

class GraphState(TypedDict):
    user_input: str
    response: str


def call_llm(state: GraphState) -> GraphState:
    llm = ChatGoogleGenerativeAI(model=os.getenv("MODEL_NAME"),
                                 google_api_key=os.getenv("GEMINI_API_KEY"),
                                 temperature=0.2)
    response = llm.invoke(state["user_input"])
    return {
        "user_input": state["user_input"],
        "response": response.text
    }

workflow = StateGraph(GraphState)
workflow.add_node("llm_mode",call_llm)
workflow.add_edge(START, "llm_mode")
workflow.add_edge("llm_mode", END)

graph = workflow.compile()


app =FastAPI(title="Modular  GenAI - Orchestrator")

class Query(BaseModel):
    user_input: str


@app.get("/health")
def health() -> dict:
    try:
        r = requests.get(f"{VECTORDB_URL}/api/v2/heartbeat",timeout=2)
        vectordb ="ok" if r.ok else r.status_code
    except Exception as e:
        vectordb = f"error: {str(e)}"
    return {"service": "orchestrator", "vectordb": vectordb}


@app.post("/generate")
def generate(q:Query) -> dict:
    if  not os.getenv("MODEL_NAME") or not os.getenv("GEMINI_API_KEY"):
        return {"error": "Missing environment variables for MODEL_NAME or GEMINI_API_KEY"}
    state = {"user_input": q.user_input, "response": ""}
    result = graph.invoke({"user_input": q.user_input})
    return {"response": result["response"]}