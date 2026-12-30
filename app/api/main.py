
import redis
from fastapi import Depends, FastAPI
from sqlalchemy import text
from sqlalchemy.orm import Session

from app.config import settings
from app.db.session import get_db

app = FastAPI(
    title="CrossExam API",
    description="Multi-agent cross-examination of supply-chain documents",
    version="0.2.0",
)

_redis = redis.Redis.from_url(settings.redis_url)


@app.get("/healthz")
def healthz():
    return {"ok": True}


@app.get("/readyz")
def readyz(db: Session = Depends(get_db)):
    db.execute(text("SELECT 1"))
    _redis.ping()
    return {"ok": True}
