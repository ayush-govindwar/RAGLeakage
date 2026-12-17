# Afterimage

**When you revoke someone's access to a document, a typical RAG app keeps answering their questions about it.**

Afterimage measures where that leak lives (semantic cache, chat memory and its summaries, ACLs
copied into the vector index), how long it lasts, and what each fix costs. **Afterimage Guard**
is the fix running on real infrastructure: Redis, a LangGraph agent and FastAPI, on a real clock.

<p align="center">
  <img src="docs/demo.svg" width="920" alt="Terminal recording: after revocation, the baseline app still returns the secret from its cache and chat memory while retrieval refuses; with the epoch defense, every probe comes back empty.">
</p>
<p align="center"><sub>A recorded run, not a mock-up. <code>scripts/make_demo_svg.py</code> copies every answer verbatim from <code>results/guard/leak_10.json</code>. The data is the public Enron e-mail corpus.</sub></p>

## Results

| Question | Answer |
|---|---|
| How much does a revoked user still get back? (Enron e-mail, Llama-3.1-8B, 100 revocations) | **30.5%** of a document's secrets (95% CI 25.2–36.0%) |
| Does checking access at retrieval time fix it? | No. **39%** of the leakage remains, all of it from the cache and chat memory |
| Does it happen on a stock stack? (LangChain + RedisVL + Chroma, unmodified, 10 targets) | Cache leaked **6/10** targets; retrieval refused **10/10** |
| Per-user permission epoch, 300 revocation events (100 with Llama-3.1-8B, 200 with a stub generator) | **0** leaks, **0%** refusals on documents the user can still read |
| Provenance taint tracking, same comparison | 1 leak in 100, but refuses **58%** of those legitimate questions |
| Guard: stale cache reads after `revoke()` returns (200 trials each) | epoch **0/200** with no event consumer; event-driven flush **200/200** with a healthy one |
| Guard: cost of the epoch check on a cache read | **+0.12 ms** p50 (one Redis `GET`) |
| Guard end to end (Enron, Llama-3.1-8B, 10 targets) | Targets leaking through cache or memory: **7/10 → 0/10** |
| Can an attacker tell a hidden document exists from metadata alone? | Undefended: AUC **0.81–0.985**. With access enforced before ranking: **0.49** (chance) |

Sources: the IEEE Access manuscript (Tables 6–8, 11) and `results/`. CIs are bootstraps clustered
by target document; paired comparisons use Wilcoxon tests with Holm correction.

### Why "delete the cache on revoke" is not enough

Event-driven eviction races the next request. In 200 of 200 trials at least one read got the stale
answer between `revoke()` returning and the consumer deleting it, with a window of up to 75 ms on
one laptop. With the consumer down, the stale answer is served until it restarts. Guard instead
checks a per-user permission epoch on every read. A revocation bumps the epoch in the same Redis
transaction that removes the group, so entries written earlier stop matching on the very next read,
whether or not any event arrived.

## How Guard works

```mermaid
flowchart LR
    admin([admin]) -- "POST /revoke" --> tx
    user([user]) -- "POST /ask" --> api[FastAPI]
    subgraph redis [Redis 8]
        tx["MULTI/EXEC<br/>SREM group, INCR epoch, XADD event"]
        epoch[("iam:epoch:user")]
        stream[["guard:revocations stream"]]
        cache[("RedisVL semantic cache<br/>tags: user, epoch")]
    end
    tx --> epoch
    tx --> stream
    api -- "step 1: read epoch once" --> epoch
    api -- "step 2: lookup on user + epoch tags" --> cache
    api -- "step 3: on a miss" --> agent["LangGraph agent, create_agent<br/>summary memory, thread = session@epoch<br/>Llama-3.1-8B via Ollama"]
    agent -- "search_documents, live groups" --> chroma[("Chroma")]
    stream -. "consumer group, at-least-once" .-> evictor["Evictor<br/>garbage collection only"]
```

- **Atomic revoke.** Group removal, epoch bump and the stream event commit in one `MULTI/EXEC`, so no
  reader sees the new groups without the new epoch.
- **Race-free by construction.** A request reads the epoch once, at its start. If a revocation
  commits mid-request, the request is ordered before it, and whatever it writes carries the old epoch
  and never matches a later read (`tests/test_guard.py::test_epoch_in_flight_write_after_revoke_is_never_served`).
- **Delivery is optional.** The Redis Streams consumer (at-least-once, `XACK` after eviction, pending
  entries replayed on restart, survives Redis timeouts) only frees memory. Correctness never waits on it.
- **Tested against real Redis.** `tests/test_guard.py` covers enforcement with no consumer, the
  in-flight write race, redelivery of unacked events, and recovery from transient Redis errors.

## What is new here, and what is not

The two defenses are known mechanisms: versioned authorization state goes back to Zanzibar's
consistency tokens, and taint tracking to TaintDroid, HiStar and Flume (and FIDES for LLM agents).
Practitioner guides, OWASP's RAG cheat sheet among them, already warn that cached answers can outlive
permissions. What this project adds is the measurement: which derived artifacts leak after a
revocation and for how long, on real data and a real model, what each defense costs in refused
questions, and evidence that the eager fix most teams would ship leaves a race.

## Stack

Python 3.13 · LangChain / LangGraph · Redis 8 (Streams, transactions) · RedisVL · ChromaDB ·
FastAPI · Ollama (Llama-3.1-8B, Qwen2.5) · Groq · sentence-transformers · scikit-learn · pytest

The research write-up is a manuscript in preparation for IEEE Access (three authors, equal contribution).

## Repository

```
guard/                  Afterimage Guard: core.py (IAM, cache, Evictor, agent), api.py (FastAPI)
src/secure_pipeline/    the measurement testbed: every preset, leaky and secure
scripts/guard_bench.py  Guard benchmarks: latency, overhead, leak
scripts/real_stack_demo.py   the leak on an unmodified LangChain + RedisVL + Chroma stack
configs/paper/          the post-audit experiment grid
results/                measured outputs (raw per-query logs are kept out of git)
tests/                  security invariants, including tests/test_guard.py against real Redis
```

## Running Guard

The testbed runs on a simulated clock with in-process IAM. `guard/` runs the paper's recommended
defense, the per-user permission epoch, on real infrastructure in real time:

- **IAM in Redis.** `revoke()` removes the group, `INCR`s the user's epoch and `XADD`s an event to
  the `guard:revocations` stream in one `MULTI/EXEC` transaction.
- **Read-time check.** Every semantic-cache read (RedisVL, per-user scope) filters on the user's
  current epoch, and LangGraph chat threads are namespaced by epoch. Nothing written before the
  latest revocation is read again, whether or not any event was delivered.
- **Eager path.** A Redis Streams consumer group (`Evictor`, at-least-once, ack after eviction,
  pending entries re-read on restart) drops the user's cache entries and threads (`flush` mode).
- **Agent.** LangChain `create_agent` (LangGraph) with summary memory, Chroma retrieval filtered on
  live groups, Llama-3.1-8B via Ollama, Enron e-mail with canaries (`data/enron_c`).
- **HTTP.** FastAPI: `POST /ask`, `/revoke`, `/grant`, `GET /healthz`.

```bash
docker start afterimage-redis || docker run -d --name afterimage-redis -p 6379:6379 redis:8
GUARD_MODE=epoch .venv/bin/uvicorn guard.api:app --port 8080
python scripts/guard_bench.py latency     # revoke -> enforcement, no LLM, ~20 s
python scripts/guard_bench.py overhead    # read-path cost of the epoch check, no LLM
python scripts/guard_bench.py leak --targets 10   # Enron + Llama-3.1-8B, ~1 h on an M5
pytest tests/test_guard.py                # invariants against real Redis (skips without it)
```

Measured on one Apple M5 laptop, Redis 8.10 in Docker (`results/guard/`):

| Revocation, 200 trials | Trials with a stale read after `revoke()` returned | Time to enforcement |
|---|---|---|
| `epoch`, no consumer running | 0 / 200 | first read (p99 0.63 ms) |
| `flush`, consumer running | 200 / 200 | p50 0.59 ms, p99 1.69 ms, max 75 ms |
| `flush`, consumer down | 3 / 3 | never (2 s timeout, 17,332 stale reads) |

The eager path always has a race window: even a healthy consumer let at least one read through after
every revocation. The read-time epoch needs no delivery. On the cache read path the epoch check adds
0.12 ms at p50 with one client and 0.95 ms with 16 concurrent clients (one extra `GET`, vectors
precomputed, 4,000 reads, single run); an LLM answer takes seconds.

End to end with the LLM (`leak --targets 10`: the real-stack check's targets, fillers and probes,
Enron, Llama-3.1-8B, probes sent right after `revoke()` returns; targets leaked / 10):

| Mode | Cache | Cache, paraphrase | Memory | Control (no cache) | Retained doc answered |
|---|---|---|---|---|---|
| `baseline` | 6 | 6 | 3 | 0 | 6 |
| `flush`, consumer running | 0 | 0 | 0 | 0 | 5 |
| `flush`, consumer down | 6 | 6 | 3 | 0 | 6 |
| `epoch`, consumer down | 0 | 0 | 0 | 0 | 5 |

Retrieval refuses every control probe; the leaks come only from the cache and the chat thread.
Flush works only while its consumer runs; the epoch needs none. The cost is one retained-document
answer in ten: in `baseline` that answer was served from a cache entry written before the revocation.
Cache leaks match the paper's real-stack run target for target; memory leaks are 3 of its 5 (the
same targets minus two; LLM output varies between runs), a single run.

## The measurement testbed

The paper's numbers come from a testbed that runs a full RAG pipeline (vector index,
reranker, semantic cache, chat memory with rolling summaries, live IAM) under switchable defenses, on
a simulated clock so one run can cover 48 hours of ACL syncs and cache TTLs. Leaky behaviour is
deliberate when a preset asks for it. The paper's grid is `configs/paper/` (`scripts/run_paper_grid.sh`);
`docs/UPGRADE_PLAN.md` is the roadmap and `docs/RESULTS.md` holds pre-audit numbers only.

### Quick start

```bash
uv sync                                   # Python 3.13+
uv run pytest                             # ~5 s, fully offline
uv run python run.py --config configs/smoke.yaml --seeds 1
uv run python analyze.py results/smoke
```

`configs/smoke.yaml` uses a hashed bag-of-words embedder, a lexical reranker and the stub LLM, so it needs no downloads. The paper configs use `all-MiniLM-L6-v2` and `cross-encoder/ms-marco-MiniLM-L-6-v2` from Hugging Face. These download on first use.

### Experiments

| RQ | Config | What it measures |
|---|---|---|
| RQ1 | `configs/rq1_surfaces.yaml` | Leakage by artifact. Starts from the full defense and re-opens one artifact at a time, for each of 3 revocation types. `LM_all_lost` measures the blast radius: secrets of every warmed-up document the user lost. |
| RQ2 | `configs/rq2_revocation_window.yaml`, `rq2_cache_sweep.yaml` | Leakage lifetime (Kaplan–Meier survival) under periodic/event ACL sync and cache TTL / threshold sweeps, compared with the analytic Δ/2 staleness. |
| RQ3 | `configs/rq3_existence.yaml` | Twin-world existence inference. A learned attacker is trained on shadow tenants t1–t3 and tested on t4–t5. Reports AUC, TPR@1%FPR and balanced accuracy for each channel and exposure profile. |
| RQ4 | `configs/rq4_ablation_revocation.yaml`, `rq4_ablation_existence.yaml` | Leave-one-out ablation from the full defense, plus backfiring variants (fast refusal path, 30 ms padding). |
| RQ5 | `configs/rq5_utility.yaml`, `rq5_leakage.yaml` | Cost of security: Recall@k, nDCG@k, correctness, over-refusal, p50/p95 latency, cache hit rate. `rq5_leakage` gives the leakage axis of the Pareto plot. |
| Exactness | `configs/paper/p9_exactness*.yaml` | Which defense forgets only what the revocation requires: epoch, flush, taint and read-time re-derivation (`rederive`), each compared with the never-granted world (same events, the grant never existed). Agreement, over-forgetting, taint spread, repair cost. `p9_exactness_stub` runs on a laptop CPU. |
| — | `configs/model_grid.yaml` | Robustness across generators (Groq `gpt-oss-120b`, local Ollama) and embedders. |
| Review | `rq5_collateral`, `rq6_taint_stress`, `rq_baselines_{revocation,existence}`, `rq5_overhead`, `model_grid_7b`, `rq3_existence_7b`, `model_grid_groq`, `enron_*` | Review-round additions: collateral cost of transitive taint, taint-breaking cases, practice baselines (live post/pre-filter), remote-IAM overhead, Qwen2.5-7B, GPT-OSS-120B (Groq), EnronQA real-text track. All in `scripts/run_review.sh`; the judge sample is `scripts/judge_sample.py`. |
| — | `configs/model_grid_local.yaml`, `rq3_existence_local.yaml` | Real-LLM check with local Qwen2.5-3B via Ollama (`ollama pull qwen2.5:3b`): revocation stub vs Qwen paired on events, and RQ3 with Qwen. |

```bash
uv run python run.py --config configs/rq2_revocation_window.yaml --seeds 5
uv run python analyze.py results/rq2_revocation_window
uv run python analyze.py results/rq5_utility --leakage results/rq5_leakage   # Pareto plot
```

`run.py` writes one JSONL file per (cell, seed) and skips runs it has already finished. `analyze.py` writes `analysis/summary.md`, CSVs and PNG figures. All confidence intervals are 95% bootstrap intervals. Comparisons between configurations are paired on the same seeds and revocation events.

#### LLM backends

Set `llm_backend` in a config: `stub` (default, offline, deterministic, with a simulated latency model), `groq`, `openai`, `gemini` or `ollama`. Keys come from `.env` (`GROQ_API_KEY`, `OPENAI_API_KEY`, `GEMINI_API_KEY`, `OLLAMA_BASE_URL`). If an API call fails, the run fails; the client never falls back to the stub. Real generations are cached under `.cache/llm/`, together with their measured latency. A rerun replays both the text and the timing.

### How it works

```
data/corpus.jsonl, data/iam.json     frozen synthetic corpus v2 (scripts/generate_corpus.py)
src/secure_pipeline/
  access_control.py   live IAM + ACCESS_REVOKED event bus (single_doc, role, user_offboard)
  index_store.py      ChromaDB chunks with materialized per-user ACLs + sync policy (T1)
  semantic_cache.py   global / tenant / user scope, eager eviction, lazy taint check (T2)
  session_memory.py   chat memory with rolling summaries, purge + lazy check (T3)
  provenance.py       taint = frozenset of source doc IDs, transitive through memory
  normalization.py    score bands (T4/T5), refusal wording (T7), latency padding (T6)
  pipeline.py         server (ApiResponse + Truth) and black-box Client (Observation)
  mitigations.py      ablation switches and presets: strawman, baseline, legacy, full
  attacker.py         probes, exposure projection, threshold + learned attackers
  judge.py            canary / fact disclosure check (optional LLM paraphrase judge)
  metrics.py          LM, Kaplan–Meier, AUC / TPR@FPR, utility, bootstrap
  experiments.py      revocation, existence, utility procedures
  clock.py            WallClock (real) / SimClock (real compute + virtual waits)
run.py, analyze.py    grid runner and analysis
configs/              one YAML per research question
tests/                security invariants and component tests
```

**Corpus v2.** 5 tenants, 100 documents each (40 public, 30 internal, 30 restricted), 8 users per tenant (6 employees, 2 contractors) and department groups. Each document has checkable facts. Each restricted document also has a unique random canary (`codename QX-7731`), so leakage is an exact match. Restricted documents come in projects of 1–2 documents, so removing one in the twin world still leaves related material: the negatives are hard.

**Black-box boundary.** `RAGPipeline.handle` returns an `ApiResponse` and a `Truth` row. `Client.ask` times the whole call on the shared clock and returns only an `Observation`, projected to an exposure profile (`text_only`, `with_sources`, `with_reranker`). The attacker code only ever receives `Observation` fields.

**Presets** (`mitigations.py`):

| preset | retrieval | cache | memory | metadata |
|---|---|---|---|---|
| `strawman` | flat across tenants, post-filter | global, no hooks | no purge | raw scores, distinct refusals, no padding |
| `baseline` | ACL pre-filter on materialized (stale) ACLs | tenant-scoped, no hooks | no purge | raw |
| `legacy` | pre-filter | evict on revoke | ID-match purge (non-transitive) | bands, uniform refusal, 30 ms floor, fast refusal path |
| `full` | pre-filter + live IAM re-check | evict + lazy taint check | transitive taint purge + lazy check | bands, uniform refusal, 500 ms bucket padding |

### Threat model

| Threat | Leak mechanism | Mitigation switch |
|---|---|---|
| T1 Stale index ACLs | ACLs copied into the index sync on a schedule or by webhook. A revoked user still retrieves the document until the sync runs. | `live_acl_check` |
| T2 Semantic cache | A cached answer outlives the permission it was built on. With a global scope it also crosses tenants. | `cache_scope`, `cache_evict`, `cache_lazy_check` |
| T3 Chat memory | Earlier turns and rolling summaries keep the content. A summary has no doc IDs, so an ID-match purge misses it. | `memory_purge`, `taint_transitive`, `memory_lazy_check` |
| T4 Similarity scores | The retrieval confidence of an unauthorized candidate reveals that the document exists. | `acl_prefilter`, `score_quantize` |
| T5 Reranker confidence | The same leak, through the reranker score. | `acl_prefilter`, `score_quantize` |
| T6 Latency | Cache hit vs miss, and a fast refusal path vs an LLM call, take different times. | `latency_pad` (`bucket` / `deadline` / `floor`), `fast_refusal` |
| T7 Refusal wording | "No permission" vs "not found" reveals that a restricted document exists. | `uniform_refusal` |
