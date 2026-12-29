
from fastapi import FastAPI

app = FastAPI(
    title="CrossExam API",
    description="Multi-agent cross-examination of supply-chain documents",
    version="0.2.0",
)


@app.get("/healthz")
def healthz():
    return {"ok": True}

