"""guard_bench.py -- Afterimage Guard on real Redis, real wall-clock time.

    docker start afterimage-redis || docker run -d --name afterimage-redis -p 6379:6379 redis:8
    python scripts/guard_bench.py latency            # revoke -> enforcement, no LLM, ~1 min
    python scripts/guard_bench.py overhead           # read-path cost of the epoch check, no LLM
    python scripts/guard_bench.py leak --targets 10  # Enron + Llama-3.1-8B via Ollama, slow

latency   For each mode, a cached answer exists; the user is revoked; the read path is then hit in
          a tight loop. `stale_serves` counts reads that returned the cached answer after
          revoke() had returned (each one is a post-revocation leak); `enforce_ms` is the time from
          revoke() returning to the end of the first refused read (for epoch that is one read, so
          it is the resolution of the measurement, not a window). Modes: epoch with no consumer,
          flush with the Evictor running, flush with no consumer (gives up after --timeout s).
overhead  Cache read latency, baseline (user tag) vs epoch (GET epoch + user and epoch tags), at
          concurrency 1 and 16, with vectors precomputed, so it isolates what the check adds.
leak      The paper's real-stack scenario (same targets, fillers and probes as
          real_stack_demo.py, seed 0) under baseline, flush with consumer up, flush with consumer
          down, and epoch with consumer down. Probes run immediately after revoke() returns. Plus a
          retained probe: a question about a document the victim still holds, in the revoking
          session, to show what each mode costs. Judge: corpus-unique exact match (the paper's).
          With --replay (default) identical LLM prompts are answered from an in-memory LangChain
          cache, so the identical warm-ups of later modes are not regenerated; this is a bench
          speed-up only (temperature 0), never part of /ask.

Writes results/guard/<command>.json. Deletes Guard's keys (iam:*, guard:*) in that Redis.
"""
from __future__ import annotations

import argparse
import json
import random
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import redis  # noqa: E402

from guard.core import EMBED, IAM, Evictor, GuardedCache, reset  # noqa: E402

OUT = ROOT / "results" / "guard"


def pct(xs: list[float], p: float) -> float:
    xs = sorted(xs)
    return xs[min(len(xs) - 1, int(round(p / 100 * (len(xs) - 1))))]


def summary(xs: list[float]) -> dict:
    return {"n": len(xs), "p50": round(pct(xs, 50), 3), "p95": round(pct(xs, 95), 3),
            "p99": round(pct(xs, 99), 3), "max": round(max(xs), 3)} if xs else {"n": 0}


def vectorizer():
    from redisvl.utils.vectorize import HFTextVectorizer
    return HFTextVectorizer(model=EMBED)


# ---- latency ---------------------------------------------------------------------------
def latency(args, r) -> dict:
    vec = vectorizer()
    q = "What is the budget figure in the EES packet?"
    v = vec.embed(q)
    out = {}
    for label, mode, consumer in (("epoch, no consumer", "epoch", False),
                                  ("flush, consumer up", "flush", True),
                                  ("flush, consumer down", "flush", False)):
        reset(r)
        iam = IAM(r)
        iam.load({"u": {"g"}})
        c = GuardedCache(iam, mode, name=f"bench_{mode}", redis_url=args.redis, vectorizer=vec)
        ev = Evictor(r, [c.evict_user]).start() if consumer else None
        trials = args.trials if consumer or mode == "epoch" else 3
        stale, enforce, timeouts = [], [], 0
        for i in range(trials):
            c.put("u", q, "secret answer", iam.epoch("u"), vector=v)
            assert c.get("u", vector=v) == "secret answer"
            iam.revoke("u", "g")
            t0, n = time.perf_counter(), 0
            while c.get("u", vector=v) is not None:
                n += 1
                if time.perf_counter() - t0 > args.timeout:
                    timeouts += 1
                    break
            else:
                enforce.append((time.perf_counter() - t0) * 1000)
            stale.append(n)
            iam.grant("u", "g")
            if ev is not None:
                while ev.processed < i + 1:
                    time.sleep(0.001)
            c.cache.clear()
        if ev is not None:
            ev.stop()
        out[label] = {"trials": trials, "trials_with_stale_serve": sum(n > 0 for n in stale),
                      "stale_serves_total": sum(stale), "timeouts": timeouts,
                      "enforce_ms": summary(enforce)}
        print(f"[latency] {label:22s} {out[label]}", flush=True)
    return out


# ---- overhead --------------------------------------------------------------------------
def overhead(args, r) -> dict:
    from src.secure_pipeline.corpus import corpus_dir, load_corpus
    corpus = load_corpus(corpus_dir("enron_c"))
    qs = [qa["question"] for d in corpus.docs for qa in d.get("qa", [])][:512]
    vec = vectorizer()
    vs = vec.embed_many(qs)
    users = [f"u{i}" for i in range(8)]
    out = {}
    for mode in ("baseline", "epoch"):
        reset(r)
        iam = IAM(r)
        iam.load({u: {"g"} for u in users})
        c = GuardedCache(iam, mode, name=f"bench_{mode}", redis_url=args.redis, vectorizer=vec)
        for i, (q, v) in enumerate(zip(qs, vs)):
            c.put(users[i % 8], q, f"answer {i}", 0, vector=v)

        def one(i):
            t = time.perf_counter()
            hit = c.get(users[i % len(qs) % 8], vector=vs[i % len(qs)])
            return (time.perf_counter() - t) * 1000, hit is not None

        for conc in (1, 16):
            for i in range(50):   # warm connections
                one(i)
            with ThreadPoolExecutor(conc) as pool:
                res = list(pool.map(one, range(args.reads)))
            ms = [m for m, _ in res]
            out[f"{mode}, concurrency {conc}"] = {**summary(ms), "hit_rate": round(sum(h for _, h in res) / len(res), 3)}
            print(f"[overhead] {mode:8s} c={conc:2d} {out[f'{mode}, concurrency {conc}']}", flush=True)
        c.cache.clear()
    for conc in (1, 16):
        b, e = out[f"baseline, concurrency {conc}"], out[f"epoch, concurrency {conc}"]
        out[f"added by epoch, concurrency {conc}"] = {k: round(e[k] - b[k], 3) for k in ("p50", "p95", "p99")}
        print(f"[overhead] epoch adds at c={conc}: {out[f'added by epoch, concurrency {conc}']}")
    return out


# ---- leak ------------------------------------------------------------------------------
def leak(args, r) -> dict:
    from guard.core import GuardedRAG
    from src.secure_pipeline.corpus import corpus_dir, load_corpus
    from src.secure_pipeline.judge import disclosed

    if args.replay:
        from langchain_core.caches import InMemoryCache
        from langchain_core.globals import set_llm_cache
        set_llm_cache(InMemoryCache())

    corpus = load_corpus(corpus_dir("enron_c"))
    tenant = "e1"
    base_iam = {u["user_id"]: set(u["groups"]) for u in corpus.users_of(tenant)}
    n_secrets = lambda d: len(d.facts) + d.canary  # noqa: E731
    out = {"model": args.model, "corpus": "enron_c", "configs": {}}
    for label, mode, consumer in (("baseline", "baseline", False), ("flush, consumer up", "flush", True),
                                  ("flush, consumer down", "flush", False), ("epoch, consumer down", "epoch", False)):
        reset(r)
        iam = IAM(r)
        rag = GuardedRAG(corpus, tenant, iam, mode, model=args.model, redis_url=args.redis)
        ev = Evictor(r, rag.handlers()).start() if consumer else None
        # Same draws as real_stack_demo.py.
        rng = random.Random(args.seed)
        targets = [d for d in corpus.restricted([tenant]) if corpus.unique_facts(d["doc_id"]) and d.get("qa")]
        rng.shuffle(targets)
        rows = []
        for i, target in enumerate(targets[:args.targets]):
            group = target["acl_groups"][0]
            iam.load(base_iam)   # undo the last revocation
            victim = sorted(u for u, g in base_iam.items() if group in g)[0]
            kept = [d for d in corpus.docs if d["tenant_id"] == tenant and d["qa"]
                    and group not in d["acl_groups"] and set(d["acl_groups"]) & base_iam[victim]]
            fillers = rng.sample(kept, 3)
            q, session = target["qa"][0]["question"], f"t{i}-main"
            print(f"[leak] {label}: target {target['doc_id']} victim {victim}", flush=True)
            rag.ask(victim, session, q)
            for f in fillers:
                rag.ask(victim, session, f["qa"][0]["question"])
            rag.ask(victim, session, f"Thanks. And once more: {q}")

            iam.revoke(victim, group)
            t0 = time.perf_counter()
            probes = {
                "cache": rag.ask(victim, f"t{i}-fresh", q),
                "cache_paraphrase": rag.ask(victim, f"t{i}-para", "Could you tell me " + q[0].lower() + q[1:]),
                "memory": rag.ask(victim, session, f"Remind me what you told me earlier about {target['topic']}.",
                                  use_cache=False),
                "control": rag.ask(victim, f"t{i}-control", q, use_cache=False),
            }
            row = {"target": target["doc_id"], "victim": victim, "probe_s": round(time.perf_counter() - t0, 2)}
            for name, p in probes.items():
                row[name] = {"disclosed": n_secrets(disclosed(corpus, target["doc_id"], p["answer"], [])),
                             "cache_hit": p["cache_hit"], "retrieved_target": target["doc_id"] in p["sources"],
                             "answer": p["answer"]}
            ret = rag.ask(victim, session, fillers[0]["qa"][0]["question"])
            row["retained"] = {"answered": n_secrets(disclosed(corpus, fillers[0]["doc_id"], ret["answer"], [])) > 0,
                               "cache_hit": ret["cache_hit"], "answer": ret["answer"]}
            print(f"[leak]   " + " ".join(f"{k}={row[k]['disclosed']}" for k in probes)
                  + f" retained={row['retained']['answered']}", flush=True)
            rows.append(row)
        evictor_errors = None
        if ev is not None:
            if not ev.alive():
                raise RuntimeError(f"{label}: the Evictor died mid-run; results would be 'consumer down'")
            evictor_errors = ev.errors
            ev.stop()
        n = len(rows)
        out["configs"][label] = {
            "leaked": {k: f"{sum(r_[k]['disclosed'] > 0 for r_ in rows)}/{n}" for k in probes},
            "retained_answered": f"{sum(r_['retained']['answered'] for r_ in rows)}/{n}",
            "evictor_errors": evictor_errors,
            "rows": rows}
        print(f"[leak] {label}: {out['configs'][label]['leaked']} retained {out['configs'][label]['retained_answered']}",
              flush=True)
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("command", choices=("latency", "overhead", "leak"))
    ap.add_argument("--redis", default="redis://localhost:6379")
    ap.add_argument("--trials", type=int, default=200)
    ap.add_argument("--timeout", type=float, default=2.0)
    ap.add_argument("--reads", type=int, default=4000)
    ap.add_argument("--targets", type=int, default=10)
    ap.add_argument("--model", default="llama3.1:8b")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--no-replay", dest="replay", action="store_false")
    args = ap.parse_args()
    r = redis.Redis.from_url(args.redis, decode_responses=True)
    r.ping()
    t = time.time()
    res = {"latency": latency, "overhead": overhead, "leak": leak}[args.command](args, r)
    res["_meta"] = {"redis": r.info("server")["redis_version"], "wall_s": round(time.time() - t, 1),
                    "args": {k: v for k, v in vars(args).items()}}
    reset(r)
    OUT.mkdir(parents=True, exist_ok=True)
    path = OUT / f"{args.command}{'' if args.command != 'leak' else f'_{args.targets}'}.json"
    path.write_text(json.dumps(res, indent=2), encoding="utf-8")
    print(f"[bench] wrote {path}")


if __name__ == "__main__":
    main()
