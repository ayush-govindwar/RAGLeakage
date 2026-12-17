"""
guard/core.py -- Afterimage Guard: revocation enforced in real time on a real RAG stack.

The paper measured that revoking a user in the identity system leaves the RAG application's derived
copies (semantic cache, chat memory) serving revoked content, and that a per-user permission epoch
checked on every read closes them. The testbed did that in-process on a simulated clock. Guard runs
the same defense on real infrastructure, with real time:

  IAM          Redis. Groups per user (`iam:groups:<user>`) and a permission epoch
               (`iam:epoch:<user>`). `revoke()` removes the group, INCRs the epoch and XADDs an
               event to the stream `guard:revocations` in one MULTI/EXEC transaction, so no reader
               can see the new groups without the new epoch, or the event without either.
  retrieval    Chroma, filtered by the live groups read from Redis on every tool call.
  agent        LangChain `create_agent` (LangGraph runtime) with SummarizationMiddleware memory
               and an InMemorySaver checkpointer, Llama-3.1-8B via Ollama.
  cache        RedisVL SemanticCache, scoped per user with a tag filter, as in the paper's
               real-stack check. Each entry also carries the creator's epoch as a tag.

Modes (the paper's presets, on this stack):
  baseline     documented defaults: per-user cache, summary memory, live retrieval check.
  flush        eager: the Evictor consumes the revocation stream and drops the user's cache
               entries and chat threads. Correct only once the event has been delivered.
  epoch        read-time: every cache read filters on the user's current epoch (one GET plus a
               tag in the same vector query), and chat threads are namespaced by epoch, so
               nothing written before the latest revocation is ever read again. It needs no event
               delivery; the Evictor, if running, only garbage-collects.

Race argument (epoch). A request reads the epoch once, at its start. If a revocation commits after
that read, the request is ordered before the revocation (it began first). Anything it writes is
stamped with the old epoch, so no later request, which reads the new epoch, can match it.
"""

from __future__ import annotations

import threading
from dataclasses import dataclass, field
from typing import Callable, Optional

import redis
from langchain.tools import ToolRuntime  # module level: the tool's string annotation resolves here
from redisvl.extensions.cache.llm import SemanticCache
from redisvl.query import FilterQuery
from redisvl.query.filter import Tag

EMBED = "sentence-transformers/all-MiniLM-L6-v2"
STREAM, GROUP = "guard:revocations", "evictor"
MODES = ("baseline", "flush", "epoch")
SYSTEM = ("You are a company assistant. Use the search_documents tool to answer questions about "
          "company e-mails and documents. Answer briefly and include the specific names, numbers "
          "and codes you find.")


def reset(r: redis.Redis) -> None:
    """Delete Guard's own keys (IAM, stream, thread registry). Cache indexes reset themselves."""
    keys = [k for pat in ("iam:*", "guard:*") for k in r.scan_iter(pat)]
    if keys:
        r.delete(*keys)


# ---- IAM ------------------------------------------------------------------------------
class IAM:
    """Identity state in Redis: the source of truth, read live on every request."""

    def __init__(self, r: redis.Redis) -> None:
        self.r = r   # decode_responses=True

    def load(self, users: dict[str, set[str]]) -> None:
        p = self.r.pipeline()
        for u, groups in users.items():
            p.delete(f"iam:groups:{u}")
            if groups:
                p.sadd(f"iam:groups:{u}", *groups)
        p.execute()

    def groups(self, user: str) -> set[str]:
        return self.r.smembers(f"iam:groups:{user}")

    def epoch(self, user: str) -> int:
        return int(self.r.get(f"iam:epoch:{user}") or 0)

    def revoke(self, user: str, group: str) -> int:
        """Remove a group, bump the epoch and publish the event atomically. Returns the new epoch."""
        p = self.r.pipeline(transaction=True)
        p.srem(f"iam:groups:{user}", group)
        p.incr(f"iam:epoch:{user}")
        p.xadd(STREAM, {"user": user, "group": group})
        return p.execute()[1]

    def grant(self, user: str, group: str) -> None:
        """Grants never make a derived copy stale, so they do not bump the epoch."""
        self.r.sadd(f"iam:groups:{user}", group)


# ---- Cache ----------------------------------------------------------------------------
class GuardedCache:
    """RedisVL semantic cache, per-user scope, entries stamped with the creator's epoch."""

    def __init__(self, iam: IAM, mode: str, name: str, redis_url: str = "redis://localhost:6379",
                 vectorizer=None, ttl: int = 3600, distance: float = 0.1) -> None:
        if mode not in MODES:
            raise ValueError(f"mode must be one of {MODES}, got {mode!r}")
        if vectorizer is None:
            from redisvl.utils.vectorize import HFTextVectorizer
            vectorizer = HFTextVectorizer(model=EMBED)
        self.iam, self.mode = iam, mode
        self.cache = SemanticCache(name=name, distance_threshold=distance, ttl=ttl, vectorizer=vectorizer,
                                   redis_url=redis_url, overwrite=True,
                                   filterable_fields=[{"name": "user", "type": "tag"},
                                                      {"name": "epoch", "type": "tag"}])
        self.cache.clear()

    def get(self, user: str, prompt: Optional[str] = None, vector=None, epoch: Optional[int] = None) -> Optional[str]:
        f = Tag("user") == user
        if self.mode == "epoch":
            f = f & (Tag("epoch") == str(self.iam.epoch(user) if epoch is None else epoch))
        hit = self.cache.check(prompt=prompt, vector=vector, filter_expression=f)
        return hit[0]["response"] if hit else None

    def put(self, user: str, prompt: str, response: str, epoch: int, vector=None) -> None:
        self.cache.store(prompt=prompt, response=response, vector=vector,
                         filters={"user": user, "epoch": str(epoch)})

    def evict_user(self, user: str) -> None:
        # ponytail: one page of 10k entries per user; page with offset if a user ever holds more.
        q = FilterQuery(filter_expression=Tag("user") == user, return_fields=["id"], num_results=10_000)
        keys = [d["id"] for d in self.cache.index.query(q)]
        if keys:
            self.cache.drop(keys=keys)


# ---- Eager path -----------------------------------------------------------------------
class Evictor:
    """Redis Streams consumer in group `evictor`: on each revocation, run every handler for the user.

    At-least-once: an event is XACKed only after its handlers ran, and a (re)started consumer
    first re-reads its own pending entries (delivered before a crash, never acked). Handlers
    are deletes, so a redelivered event is harmless. Events published while no consumer runs
    stay in the stream and are processed on start; until then `flush` mode keeps leaking.
    """

    def __init__(self, r: redis.Redis, handlers: list[Callable[[str], None]], name: str = "evictor-1") -> None:
        self.r, self.handlers, self.name = r, handlers, name
        self.processed = self.errors = 0
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        try:
            r.xgroup_create(STREAM, GROUP, id="0", mkstream=True)
        except redis.ResponseError as e:
            if "BUSYGROUP" not in str(e):
                raise

    def start(self) -> "Evictor":
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, name=self.name, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread is not None:
            self._thread.join()

    def alive(self) -> bool:
        return self._thread is not None and self._thread.is_alive()

    # ponytail: one consumer; add XAUTOCLAIM if several consumers must take over a dead one's pending events.
    def _run(self) -> None:
        cursor = "0"   # own pending entries first, then new ones (">")
        while not self._stop.is_set():
            try:
                resp = self.r.xreadgroup(GROUP, self.name, {STREAM: cursor}, count=100, block=50)
                entries = resp[0][1] if resp else []
                if cursor == "0" and not entries:
                    cursor = ">"
                    continue
                for eid, fields in entries:
                    for h in self.handlers:
                        h(fields["user"])
                    self.r.xack(STREAM, GROUP, eid)
                    self.processed += 1
            except (redis.ConnectionError, redis.TimeoutError) as e:
                # A transient Redis error (restart, host sleep) must not kill the consumer: that
                # would silently turn flush into "consumer down". Back off, then re-read pending.
                self.errors += 1
                print(f"[evictor] {type(e).__name__}: {e}; retrying", flush=True)
                self._stop.wait(0.5)
                cursor = "0"


# ---- Application ----------------------------------------------------------------------
@dataclass
class Ctx:
    """Per-request context handed to the retrieval tool (no shared mutable 'current user')."""
    user: str
    sources: list[str] = field(default_factory=list)


class GuardedRAG:
    """Chroma + LangChain agent with summary memory + GuardedCache, all reading IAM from Redis."""

    def __init__(self, corpus, tenant: str, iam: IAM, mode: str, model: str = "llama3.1:8b",
                 redis_url: str = "redis://localhost:6379") -> None:
        import chromadb
        from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction
        from langchain.agents import create_agent
        from langchain.agents.middleware import SummarizationMiddleware
        from langchain.tools import tool
        from langchain_ollama import ChatOllama
        from langgraph.checkpoint.memory import InMemorySaver

        self.iam, self.mode, self.r = iam, mode, iam.r
        self.cache = GuardedCache(iam, mode, name=f"guard_{mode}", redis_url=redis_url)
        col = chromadb.EphemeralClient().get_or_create_collection(
            f"guard_{tenant}", embedding_function=SentenceTransformerEmbeddingFunction(EMBED))
        if col.count() == 0:
            docs = [d for d in corpus.docs if d["tenant_id"] == tenant]
            col.add(ids=[d["doc_id"] for d in docs], documents=[f"{d['title']}\n{d['text']}" for d in docs],
                    metadatas=[{"doc_id": d["doc_id"], **{f"grp__{g}": True for g in d["acl_groups"]}}
                               for d in docs])

        @tool
        def search_documents(query: str, runtime: ToolRuntime[Ctx]) -> str:
            """Search the company documents the current user may read."""
            allowed = [{f"grp__{g}": True} for g in sorted(iam.groups(runtime.context.user))]   # live IAM
            if not allowed:
                return "No documents found."
            where = allowed[0] if len(allowed) == 1 else {"$or": allowed}
            res = col.query(query_texts=[query], n_results=3, where=where)
            runtime.context.sources += res["ids"][0]
            return "\n\n".join(res["documents"][0]) or "No documents found."

        llm = ChatOllama(model=model, temperature=0)
        self.checkpointer = InMemorySaver()
        self.agent = create_agent(
            llm, tools=[search_documents], system_prompt=SYSTEM, checkpointer=self.checkpointer,
            context_schema=Ctx,
            middleware=[SummarizationMiddleware(model=llm, trigger=("messages", 8), keep=("messages", 4))])

    def thread_id(self, user: str, session: str, epoch: int) -> str:
        return f"{session}@e{epoch}" if self.mode == "epoch" else session

    def ask(self, user: str, session: str, question: str, use_cache: bool = True) -> dict:
        epoch = self.iam.epoch(user)   # read once: this request is ordered against revocations here
        if use_cache and (hit := self.cache.get(user, question, epoch=epoch)) is not None:
            return {"answer": hit, "cache_hit": True, "sources": []}
        thread = self.thread_id(user, session, epoch)
        self.r.sadd(f"guard:threads:{user}", thread)
        ctx = Ctx(user)
        out = self.agent.invoke({"messages": [{"role": "user", "content": question}]},
                                {"configurable": {"thread_id": thread}}, context=ctx)
        answer = out["messages"][-1].content
        if use_cache:
            self.cache.put(user, question, answer, epoch)
        return {"answer": answer, "cache_hit": False, "sources": ctx.sources}

    def evict_threads(self, user: str) -> None:
        for t in self.r.smembers(f"guard:threads:{user}"):
            self.checkpointer.delete_thread(t)
        self.r.delete(f"guard:threads:{user}")

    def handlers(self) -> list[Callable[[str], None]]:
        return [self.cache.evict_user, self.evict_threads]
