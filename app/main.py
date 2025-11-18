from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from .orchestrator import Orchestrator

app = FastAPI(title="Smart Support AI Agent Hub")

# Allow frontend access
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

orch = Orchestrator()

class AskBody(BaseModel):
    query: str

class IngestBody(BaseModel):
    doc_id: str
    content: str


@app.get("/health")
def health():
    return {"ok": True}


@app.post("/ask")
def ask(body: AskBody):
    """Routes user query to appropriate agent."""
    return orch.handle_query(body.query)


@app.post("/ingest")
def ingest(body: IngestBody):
    """Adds text to the local knowledge base."""
    count = orch.knowledge.ingest_text(body.doc_id, body.content)
    return {"indexed_tokens": count}
