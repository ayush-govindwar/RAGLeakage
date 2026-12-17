"""
guard/api.py -- HTTP front for Afterimage Guard.

    docker start afterimage-redis || docker run -d --name afterimage-redis -p 6379:6379 redis:8
    GUARD_MODE=epoch .venv/bin/uvicorn guard.api:app --port 8080

    curl -s localhost:8080/ask -H 'content-type: application/json' \
         -d '{"user": "e1_beck", "session": "s1", "question": "..."}'
    curl -s localhost:8080/revoke -H 'content-type: application/json' \
         -d '{"user": "e1_beck", "group": "e1_beck_inbox"}'

Env: GUARD_MODE (baseline|flush|epoch, default epoch), GUARD_MODEL (llama3.1:8b),
GUARD_TENANT (e1), GUARD_CORPUS (enron_c), REDIS_URL. Startup loads the tenant's users and groups
into Redis, replacing whatever IAM state was there.
"""

from __future__ import annotations

import os
import sys
from contextlib import asynccontextmanager
from pathlib import Path

import redis
from fastapi import FastAPI
from pydantic import BaseModel

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from guard.core import IAM, Evictor, GuardedRAG, reset  # noqa: E402
from src.secure_pipeline.corpus import corpus_dir, load_corpus  # noqa: E402

MODE = os.environ.get("GUARD_MODE", "epoch")
TENANT = os.environ.get("GUARD_TENANT", "e1")
REDIS_URL = os.environ.get("REDIS_URL", "redis://localhost:6379")
state: dict = {}


@asynccontextmanager
async def lifespan(_: FastAPI):
    r = redis.Redis.from_url(REDIS_URL, decode_responses=True)
    reset(r)
    corpus = load_corpus(corpus_dir(os.environ.get("GUARD_CORPUS", "enron_c")))
    iam = IAM(r)
    iam.load({u["user_id"]: set(u["groups"]) for u in corpus.users_of(TENANT)})
    rag = GuardedRAG(corpus, TENANT, iam, MODE, model=os.environ.get("GUARD_MODEL", "llama3.1:8b"),
                     redis_url=REDIS_URL)
    ev = Evictor(r, rag.handlers()).start() if MODE != "baseline" else None
    state.update(iam=iam, rag=rag, evictor=ev)
    yield
    if ev is not None:
        ev.stop()


app = FastAPI(title="Afterimage Guard", lifespan=lifespan)


class AskReq(BaseModel):
    user: str
    session: str
    question: str
    use_cache: bool = True


class GroupReq(BaseModel):
    user: str
    group: str


@app.post("/ask")
def ask(req: AskReq) -> dict:
    return state["rag"].ask(req.user, req.session, req.question, use_cache=req.use_cache)


@app.post("/revoke")
def revoke(req: GroupReq) -> dict:
    return {"epoch": state["iam"].revoke(req.user, req.group)}


@app.post("/grant")
def grant(req: GroupReq) -> dict:
    state["iam"].grant(req.user, req.group)
    return {"ok": True}


@app.get("/healthz")
def healthz() -> dict:
    ev = state.get("evictor")
    return {"mode": MODE, "events_processed": ev.processed if ev else None}
