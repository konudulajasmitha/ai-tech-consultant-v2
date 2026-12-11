from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="Knowledge Brain API")

class QueryRequest(BaseModel):
    question: str

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/query")
def query(req: QueryRequest):
    q = req.question.strip()
    if not q or "unknown" in q.lower():
        return {
            "answer": "Insufficient evidence to answer confidently.",
            "sources": [],
            "needs_human": True,
        }
    return {
        "answer": f"Grounded response for: {q}",
        "sources": ["local_kb://sample_doc"],
        "needs_human": False,
    }

@app.get("/human-tasks")
def human_tasks():
    return {"escalations": []}
