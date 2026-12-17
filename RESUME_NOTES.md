# Resume notes: Afterimage

Every number below traces to a file. If a number isn't in this table, don't put it on the resume.

## Resume entry

**Afterimage: Post-Revocation Leakage in Multi-Tenant RAG** · Python, LangChain/LangGraph, Redis, ChromaDB, FastAPI, Ollama
Research project, VIT · manuscript in preparation for IEEE Access
(once submitted: "manuscript under review, IEEE Access"; once accepted: list it under Publications)

- Found that revoking a user's access in IAM does not revoke a RAG app's derived copies (vector-index ACLs, semantic cache, chat-memory summaries). On real Enron e-mail with Llama-3.1-8B, revoked users still recovered 30.5% of a document's secrets.
- Showed that a published retrieval-time access-control design leaves 39% of that leakage, served from cache and memory. Reproduced the leak on an unmodified LangChain + Chroma + RedisVL stack (cache 6/10, memory 5/10 targets) while retrieval refused every request.
- Compared defenses for derived state head to head: a per-user permission epoch reached 0 leaks in 300/300 revocation events with 0% refusals on documents the user still holds, while provenance taint refused 58%.
- Built Afterimage Guard, real-time revocation on Redis: atomic MULTI/EXEC revoke + epoch bump + Redis Streams event, and an epoch-filtered RedisVL cache with LangGraph threads namespaced by epoch. 0/200 stale reads with the event consumer down, against 200/200 for an eager Streams-driven flush, at +0.12 ms p50 read overhead; end to end on Enron with Llama-3.1-8B, cache and memory leaks fell from 6/10 and 3/10 targets to 0/10.
- Built a twin-world existence-inference attack (gradient boosting on response metadata): AUC 0.81–0.98 against an undefended app, chance level with the defense. Statistics: target-clustered bootstrap CIs, paired Wilcoxon with Holm correction.

Shorter variant (3 lines): keep bullets 1, 3 and 4.

Final 4-bullet version (8 Nov 2026):

- Showed that revoking a user's access in a multi-tenant RAG app leaves their cached answers and chat memory serving the data: on real Enron e-mail with Llama-3.1-8B, revoked users still recovered 30.5% of a document's secrets.
- Found that the standard fix, enforcing access at retrieval time, still leaves 39% of that leakage; reproduced it on an unmodified LangChain + RedisVL + Chroma stack, where 6/10 targets leaked through the cache while retrieval refused all 10.
- Compared defenses over 300 revocation events: a per-user permission epoch cut leakage to zero with no refusals of still-permitted questions, while provenance taint tracking also reached near zero but refused 58% of them.
- Built Afterimage Guard, a real-time revocation layer (Redis MULTI/EXEC, Redis Streams consumer group, LangGraph agent, FastAPI): 0/200 stale reads with its event consumer down vs 200/200 for event-driven cache flushing, at +0.12 ms p50; end to end, leaking targets fell from 7/10 to 0/10.

Swap-in: Built a metadata-only existence-inference attack (gradient boosting on latency and refusal signals): AUC up to 0.98 against an undefended app, chance (0.49) once access is enforced before ranking.

"7/10" = targets with any cache, paraphrase or memory leak in `results/guard/leak_10.json` (baseline), 0/10 for epoch.

## Claim to source

| Claim | Value | Source |
|---|---|---|
| Baseline leakage, Enron, Llama-3.1-8B | LM 0.305 [0.252, 0.360], new 0.100, 100 events | Access paper Table 6 |
| Retrieval-time design leaves | 0.118 (39% of 0.305), cache 0.100, memory 0.045 | Table 6, §VIII-D |
| Epoch | 0.000 in 100/100 model and 200/200 stub events | §VIII-D, Table 8 |
| Taint | 0.003 (1/100), refuses 0.577 of retained-doc questions; epoch 0.000 | Table 8 |
| Real stack (Llama-3.1-8B) | cache 6/10, memory 5/10, control 0/10 | §VIII-F, `results/real_stack_demo/demo.json` |
| Existence AUC | strawman 0.814 Enron, 0.974–0.985 synthetic; baseline 0.491 | Tables 7, 11 |
| Ablation | dropping transitive taint brings back 0.320 | §IX-D |
| Guard, stale reads after revoke | epoch 0/200; flush (consumer up) 200/200, max 75 ms; flush (down) never | `results/guard/latency.json` |
| Guard, epoch read overhead | +0.117 ms p50 (c=1), +0.952 ms p50 (c=16) | `results/guard/overhead.json` |
| Guard, leak on LLM stack (Enron, Llama-3.1-8B) | baseline cache 6/10, memory 3/10, control 0/10; flush (consumer down) same as baseline; flush (up) and epoch (consumer down) 0/10 on every probe; retained answered 6/10 baseline, 5/10 epoch | `results/guard/leak_10.json` |

## Questions an interviewer will ask

**"The user saw the data before. Why is re-showing it a leak?"**
Three reasons. Re-disclosure is split out (LM_re vs LM_new) and reported separately. A shared cache turns it into new disclosure: insiders reach AUC 0.62 against a tenant-shared cache. And it violates complete mediation, which compliance cares about (offboarded staff, department movers).

**"Was this a real system or a simulation?"**
Both, and I keep them apart. The data and the models are real: Enron e-mail, EnronQA questions, Llama-3.1-8B. The grid runs used the testbed's pipeline with a simulated clock, so one run can cover 48 h. The real-stack check and Guard use unmodified LangChain, RedisVL and Chroma, plus real Redis on a wall clock.

**"Why an epoch and not taint, which sounds smarter?"**
Measured: both reach (near) zero, but taint refused 58% of questions about documents the user still held, and epoch refused none. Taint also made more authorization decisions (8.87 vs 7.87 per query). Taint only pays off when per-source attribution matters, e.g. reclassifying one document without wiping bystanders' sessions. That case wasn't measured.

**"Why not just evict on the revocation event?"**
Guard measured it. Even with a healthy consumer, every one of 200 revocations let at least one stale read through (window up to 75 ms). With the consumer down it leaks until restart. The read-time epoch check doesn't depend on delivery.

**"What about a race between revoke and an in-flight request?"**
A request reads the epoch once, at its start. If the revocation commits later, the request is ordered before it. Anything it writes is stamped with the old epoch and never matches a later read. `tests/test_guard.py::test_epoch_in_flight_write_after_revoke_is_never_served` checks this.

**"Is the epoch / taint idea new?"**
No. Versioned authorization state is old (Zanzibar's consistency tokens; "policy epoch in the cache key" is common
practitioner advice), and taint tracking goes back to TaintDroid, HiStar and Flume, with FIDES and CaMeL for LLM agents.
What's new is the measurement: which derived artifacts leak after revocation and for how long, on real data, and what each
defense costs (taint refuses 58% of legitimate questions, epoch none; an eager Streams flush still serves stale reads).

**"Why MULTI/EXEC?"**
So no reader can see the new groups without the new epoch, and the stream event can't exist without both.

**"Delivery semantics of the consumer?"**
At-least-once. XACK happens only after eviction, and a restarted consumer re-reads its pending entries first. Eviction is a delete, so redelivery is harmless. One consumer, so no XAUTOCLAIM; that's the known next step.

**"What does the epoch cost?"**
After a revocation the user's open session starts fresh and cached answers are regenerated: retained-document recall in that session falls from 0.394 to 0.272. A fresh session is unaffected (0.969–0.987). On the read path the check adds one Redis GET.

**"Limitations?"**
One 4-bit 8B model and 100 events per cell on Enron. Single-document revocation only on Enron. Exact-match judge, so every figure is a lower bound; the model judge is unvalidated. A user who re-types content in their own words defeats every artifact-level defense. Guard numbers are from one laptop and a single run. (Why memory 3/10 in Guard and 5/10 in the paper's real-stack check? Same targets and probes; cache leaks match target for target, and the 3 memory leaks are a subset of the 5. Multi-turn LLM output varies between runs.)

**"What was your part?"** (three equal-contribution authors)
Answer truthfully and specifically. Name the modules you wrote, the experiments you ran and the analysis you did.

## Don't claim

- "Production system" or "deployed": Guard is a local service with benchmarks.
- "Published" or "co-author of a publication": not until it is accepted. Until then it is a
  manuscript; equal contribution with two co-authors, so say "we" for the paper and "I" only for your parts.
- "Novel defense" or "invented the epoch": both mechanisms are known; the contribution is the measurement and comparison.
- "First to find the problem": OWASP's RAG cheat sheet and practitioner posts already warn about stale cached answers.
  Say "first per-artifact measurement we found", which is what the paper claims.
- "Validated LLM judge": the 150-row labelling was never done.
- "Real-time" for the paper's grid runs: they used a simulated clock. Real time applies only to Guard.
- Numbers from `docs/RESULTS.md` (pre-audit).
