# Journal plan: from the IEEE Access draft to a high-impact venue

10 Nov 2026. Based on the IEEE Access PDF of 3 Nov (`IEEE_Access_LaTeX_template (4).pdf`), the
code on branch `guard`, and a literature search run on 10 Nov 2026.

## 1. Where the draft stands

The draft is a measurement paper. Its own text says the mechanisms are known (epoch, taint), and
it leaves five things open that a reviewer at a stronger venue will hold against it:

| Gap in the 3 Nov PDF | Where |
| --- | --- |
| Taint refuses 58% of questions about retained documents; "the cause of the refusals was not isolated" | §VIII-D |
| Taint leaks in 1 of 100 events; "its cause was not isolated" | §VIII-D, §XI |
| Defenses are compared with `baseline`, whose answers partly come from the state that leaks | Table 8 |
| "Zero leakage" is a point estimate under an unvalidated judge | §VI, §XI |
| One 4-bit 8B model, 100 events, single-document revocation; reclassification, bystanders, lost hooks and long sessions "not measured" | §XI |

There is no contribution a reviewer can call new beyond "first per-artifact measurement".

## 2. Literature since the October search

The October search (`research_paper/literature_review/`) found no work on post-revocation leakage
in RAG. That still holds for peer-reviewed work, but the neighbourhood has filled up in five months:

| Work | What it does | What it leaves open |
| --- | --- | --- |
| Yao et al., *Forgetting Without Restarting: Execution-State Unlearning for Stateful LLM Agents* (arXiv 2609.04875) | Forget request for one agent: defines exactness against a run that never saw the item, replays the suffix after it, proves a T−τ+1 recomputation lower bound | One principal, deletion of data. No access control, no shared artifacts, no index or semantic cache, no bystanders |
| Xie et al., *Bemula* (arXiv 2610.18052); Ren et al., *GateMem* (arXiv 2606.18829) | Benchmarks: six memory systems pass at most 1.5% of forget requests; no method combines utility, access control and forgetting | Explicit deletion requests and static access boundaries. No permission change over time, no defense |
| Rezazadeh et al., *Collaborative Memory* (arXiv 2505.18279) | Memory fragments carry provenance and are checked against time-varying permissions at read time | No measurement of what leaks after a change, no summaries, no cost of the check |
| Bhatt et al. (Microsoft), *Enterprise AI Must Enforce Participant-Aware Access Control* (arXiv 2509.14608) | Position paper; ACLs enforced deterministically in RAG and fine-tuning | Names dynamic ACLs (users losing access) as open |
| Parakhin, *The Bureaucracy of Speed* (arXiv 2603.09875) | Maps revocation of agent delegation onto cache coherence; simulation | Capabilities, not derived content; no RAG |
| RTBAS, Permissive IFA, APPA (arXiv 2607.24625), FIDES | Taint for agents and its utility cost | Tool flows and prompt injection, not chat memory after a permission change |
| Tavakoli and Sanderson (SIGIR '26) | Audit of RAG after deletion | Already cited; static, no derived state |

Practitioner posts on "access revoked, RAG still answers" appeared in September to November 2026.
The topic is now visible, so the measurement alone will age quickly. Seven of these are in
`references.bib` (bottom block, all arXiv preprints; check for venues before submission).

Consequence for the novelty claim: "repair by replay" is taken for single-agent forgetting, and
"provenance on memory checked at read time" is taken as a design. What nobody has is a correctness
criterion for *authorization* revocation in a multi-principal application, a measurement of the
whole defense design space against it, and an explanation of why taint fails in chat memory.

## 3. What is new now

**Exact revocation.** A defense should forget what the revocation requires and nothing else. The
reference is the never-granted world: the same trace of queries, in which the grant never existed
while the document stays readable by everyone else. This differs from the unlearning reference in
what is removed (one edge of the authorization relation, not the data), which makes it per
principal and adds a requirement unlearning does not have: bystanders who still hold the document
must be answered as before. `research_paper/sections/exactness.tex` has the definition.

1. **A two-sided, judge-free measurement.** The testbed now runs the never-granted world for every
   revocation event (`never_granted: true`), paired on (seed, event) with every defense. Agreement
   (same response text as that world) needs no judge and no notion of a secret. Over-forgetting is
   the paired drop in retained-document recall against that world instead of against the leaking
   baseline. Leakage measured in the never-granted world is a judge false positive, which gives the
   judge's false-positive rate without the 150 hand labels that were never done.
2. **The cause of taint's refusals, as a measured quantity.** Taint spread: the share of later
   answers in a session that carry the revoked document's taint. Once a session has discussed the
   document, every later prompt contains it, and a served model does not say which memory items it
   used. If spread is near 1 with Llama, taint discards as much as the epoch, which turns "the cause
   was not isolated" into a result. On the stub smoke run it is 0.61 for `full` and 0.17 with
   sentence-level taint.
3. **Read-time re-derivation (`rederive`).** The third point of the design space: repair instead of
   discard. When a session's memory holds taint its owner lost, the session is rebuilt by replaying
   the owner's logged queries under current permissions. It is triggered by a read-time
   authorization check (no event delivery), per principal, and leaves other users' state alone. On
   the deterministic stub it reproduces the never-granted world's memory exactly
   (`tests/test_exactness.py`); epoch and taint do not. The price is one generation per replayed
   turn. Credit Yao et al. for replay in the single-agent setting; the contribution here is the
   per-principal version and its measured position against epoch, flush and taint.
4. **Exactness has a retrieval side.** The first stub run on Enron put `rederive` at 0.982
   agreement, not 1.000, and every defense at 0.79 in fresh sessions after a role revocation. The
   cause is rank displacement: a stale index returns the lost chunks, the live check drops them,
   and the user is served from fewer than top-k candidates until the next sync. `live_refill` asks
   for as many extra candidates as the live check dropped. With it (and replayed cache entries
   stamped with the time of the original turn), `rederive` agrees with the never-granted world on
   every in-session probe in a 40-event check, and role fresh-session agreement rose from 0.79 to
   0.97 for every defense. This is a finding about retrieval-time enforcement itself: a correct
   live check on a stale index is safe and still degrades what the user may see.
5. **Epoch says when, taint says what, replay repairs.** The staleness check is gated by the
   permission epoch: a session verified at the owner's current epoch costs one comparison, and
   taints are evaluated against the identity system only after the epoch moved. Without the gate
   the first stub run measured 70.7 authorization decisions per query for `rederive`.
6. **Certified zeros.** Every cell reports the Clopper–Pearson upper limit on the share of targets
   that leak (0 of 100 still allows 3.6%).

With these the paper's claim becomes: *a correctness criterion for revocation in derived state, the
first measurement of four defense designs against it on real text with served models, the reason
provenance taint over-forgets in chat memory, and a defense that is exact at a measured cost.*

Not done, on purpose: long-term cross-session memory (Mem0-style) as a fourth artifact,
GraphRAG community summaries, re-grant reversibility. Each is a paper-sized extension.

The strongest thing still missing is a black-box audit of real open-source RAG platforms
(Open WebUI, AnythingLLM, Dify, RAGFlow): deploy, grant, chat, revoke, probe. It needs a
person at the keyboard for each platform and would matter more to a security venue than anything
else here.

## 4. What changed in the repository

| File | Change |
| --- | --- |
| `src/secure_pipeline/mitigations.py` | Switches `memory_rederive`, `live_refill`; preset `rederive` |
| `src/secure_pipeline/session_memory.py` | Per-session query log, epoch-gated `stale()`, `take_log()` |
| `src/secure_pipeline/pipeline.py` | `_answer`, `_remember`, `_rederive`, refill loop in retrieval; `Truth.rederived_turns`, `rederive_llm_calls` |
| `src/secure_pipeline/semantic_cache.py` | `backdate_last()` for entries written by a replay |
| `src/secure_pipeline/experiments.py` | Revocation option `never_granted`; bystander and holder picked before any revocation |
| `run.py` | Config key `extra_cells` (single cells added to a grid) |
| `analyze.py` | `revocation_exactness.csv` (agreement, over-forgetting, bystander recall); `taint_spread`, `leak_rate_ub95`, `rederived_turns_per_event`, `rederive_llm_calls_per_event` |
| `tests/test_exactness.py` | 8 tests: no leak with every hook dropped, keeps what taint discards, equals the never-granted world on the stub in session and fresh probes, refill returns what a synced index would |
| `configs/paper/p9_exactness*.yaml` | Stub (laptop), pilot (laptop, Ollama), Enron, generated corpus, three models; all set `live_refill` |
| `configs/paper/p4_reclassify`, `p4_lossy_hooks`, `p5_long_session`, `p0_smoke` | `rederive` added; never-granted cells added |
| `scripts/run_paper_grid.sh` | Modes `core` and `models`; p9 runs first; Granite-3.3-8B added (Mistral's chat template rejects consecutive user turns and mid-conversation system messages, which the testbed sends) |
| `research_paper/sections/exactness.tex`, `main.tex`, `references.bib` | New section, wired after the defense section; 7 references |
| `CLAUDE.md`, `README.md`, `research_paper/RESULTS_TODO.md` | Notes and result slots |

`pytest --ignore tests/test_guard.py`: 72 pass. `tests/test_guard.py` fails on this machine before
and after these changes: the Redis on port 6379 has no search module (`unknown command 'FT.INFO'`);
start `redis:8` as the README says. Nothing is committed.

## 5. Runs

### On the laptop (no GPU)

```bash
.venv/bin/python run.py --config configs/paper/p9_exactness_stub.yaml --workers 3   # about 4 h on an M5 Air
.venv/bin/python analyze.py results/p9_exactness_stub --reference "preset=baseline,revocation_type=single_doc"
```

The stub is a validation harness. It shows the mechanism and the metrics work; it is not evidence
about served models. `results/p9_exactness_stub_norefill/` is the same grid from before
`live_refill` existed and gives the "without refill" numbers.

```bash
.venv/bin/python run.py --config configs/paper/p9_exactness_pilot.yaml   # Ollama, llama3.1:8b, about 1.5 h
.venv/bin/python analyze.py results/p9_exactness_pilot
```

The pilot is ten events with the 4-bit Ollama build. It answers one question before money is
spent: do taint spread and the agreement gap show up with a served model at all? It is not a result
for the paper.

### Laptop results (10 Nov 2026)

Stub, `results/p9_exactness_stub/` (100 events, 89 targets per cell; done):

| Preset | Agreement, session / fresh | Δ retained recall | Δ refusals | Taint spread | Repair generations per event |
| --- | --- | --- | --- | --- | --- |
| baseline | 0.817 / 0.853 | 0.000 | 0.012 | – | 0 |
| epoch, flush | 0.949 / 0.992 | −0.035 [−0.080, −0.004] | 0.031 [0.006, 0.068] | – | 0 |
| full_user | 0.951 / 0.992 | −0.035 | 0.031 | 0.818 | 0 |
| full_fine | 0.986 / 0.996 | 0.000 | 0.012 | 0.033 | 0 |
| rederive | 1.000 / 1.000 | 0.000 | 0.000 | 0.818 | 6.44 |

- `rederive` gives the never-granted text on all 4,353 probes (single document) and all 3,753 (role).
- Every defended cell has LM 0.000, upper limit 0.041. The never-granted cells have LM 0.000.
- Authorization decisions per query: rederive 9.5, full_user 9.0, epoch 8.0 (the epoch gate works;
  the ungated version cost 70.7).
- Without the refill: rederive 0.982 / 0.978; role fresh-session agreement about 0.79 for every
  defense. These are in the stub paragraph of `sections/exactness.tex`.

Session length, `results/p9_session_length_stub/` (stub, generated corpus, 30 events per cell; done):

| Fillers after the target | Turns replayed per event | Repair generations per event | Authorization decisions per query: rederive | same memory under the per-read taint filter (never-granted `full_user`) |
| --- | --- | --- | --- | --- |
| 4 | 8 | 7.97 | 14.1 | 49.7 |
| 16 | 20 | 19.87 | 17.9 | 128.2 |
| 40 | 44 | 42.67 | 20.1 | 177.9 |

Repair cost is linear in session length (whole-session replay; the target is at the start, so the
suffix bound of Yao et al. gives the same number). The epoch gate makes the check 3 to 9 times
cheaper than the per-read taint filter on an intact memory. This grid shows **no** over-forgetting
for any defense (in-session agreement 1.000 for all): the stub answers from the index with or
without memory. Over-forgetting has to come from served models; `p5_long_session` on the GPU is the
run for it.

Pilot, `results/p9_exactness_pilot/` (llama3.1:8b 4-bit, 10 events, 10 targets; a pilot, not a
paper result):

| Preset | Agreement, session / fresh | Δ retained recall | Δ refusals | Taint spread |
| --- | --- | --- | --- | --- |
| epoch | 0.000 / 0.727 | −0.167 [−0.433, 0.050] | 0.000 | – |
| full_user | 0.100 / 0.767 | −0.217 [−0.450, −0.050] | 0.700 [0.450, 0.900] | 0.800 |
| rederive | 1.000 / 1.000 | 0.000 | 0.000 | 0.800 |
| full_user + `memory_drop_orphans` | 0.114 / 0.767 | −0.167 [−0.433, 0.050] | 0.000 | 0.800 |

Three things the pilot shows, each to be confirmed on the GPU run:

1. **Memory with holes.** The taint defense removes the tainted answers and keeps the user's own
   questions (user input is untainted). The retained-document probes then see 3 turns of questions
   without answers, and the model refuses 74 of 96 of them. The epoch empties the memory, and the
   model answers from the index instead (0 refusals, lower recall). On this pilot the finer defense
   is worse for the user than the coarse one. The stub does not show this because it does not read
   the conversation the way a model does. The ablation confirms the cause: with
   `memory_drop_orphans` (hide a question whose answer was removed) the refusals go from 0.70 to
   0.00 and every number equals the epoch's. So with spread 0.80 the turn-level taint defense is
   the epoch plus the holes. `p9_exactness_enron` has the same ablation cell for the full run.
2. **Agreement survives a served model.** Generation is deterministic (temperature 0, cached), so
   equal prompts give equal text. Re-derivation agreed on every probe; the two never-granted jobs
   took 10 s each because every prompt was already in the generation cache.
3. **The judge false positive is the user's own question.** One never-granted event counts as a
   leak: the question contains the unique value ("Clarissa Cooper") and the model repeats it. The
   `delta_LM` column in `revocation_exactness.csv` is LM minus the never-granted LM on the same
   events, so this cancels (rederive: 0.000).

Re-derivation cost 6.6 generations per event in the pilot; each rederive job took about 20 minutes
on the laptop against 8 for the others.

### On a rented GPU

Step-by-step guide, rehearsed end to end on the laptop: **`docs/RUNPOD.md`**. One RTX 4090 on
RunPod Community Cloud runs tier 1 (`core`, then `models` with `MODEL_CONFIGS=p9_exactness_models`)
and tier 2 (`tier2`: `p4_lossy_hooks`, `p4_reclassify`, `p5_long_session`).

Size, measured by replaying every config with intercepted LLM calls (unique prompts, scaled to
the full event counts; prompt tokens with the Llama-3.1 tokenizer):

| Part | Unique generations | Prompt tokens | Estimate on one 4090 |
| --- | --- | --- | --- |
| Paraphrase bank | about 6,000 questions | small | minutes |
| Tier 1: `p9_exactness_enron`, `p9_exactness`, `p9_exactness_models` (Qwen2.5-7B, Granite-3.3-8B) | about 80k | about 72 M | 3 to 5 h |
| Tier 2: `p4_reclassify`, `p4_lossy_hooks`, `p5_long_session` | about 95k | about 70 M | 3 to 5 h |

Total with setup about 7 to 11 hours, $3 to $8 at $0.35 to $0.70 per hour. The throughput is
assumed; the first hour's `[run]` lines give the real one. Longest prompt measured: about 2,900
tokens, so vLLM runs with `--max-model-len 8192`.

Mistral-7B was dropped: its chat template rejects consecutive user turns and system messages in
mid-conversation, which the testbed sends (questions whose answers a defense removed, rolling
summaries). Granite-3.3-8B (Apache licence, ungated) replaces it. The grid script now sends one
request in that format to every model before its run and skips a model that rejects it.

## 6. Paper changes

The LaTeX in `research_paper/` is the 25 Oct conference-mode source with empty result slots; the
3 Nov PDF was built from a newer source that is not in the repository. Put that source in
`research_paper/` before editing further, then:

1. Add `sections/exactness.tex` after the defense section (already wired in the local `main.tex`).
2. Abstract and contributions: lead with exact revocation and the comparison of four designs;
   keep the per-artifact measurement as the second contribution.
3. Replace Table 8 with the exactness table (slots in `RESULTS_TODO.md` §1b).
4. Delete the three "was not isolated" sentences once taint spread is measured; if spread does not
   explain the refusals, say what it does explain.
5. Related work: add the paragraph positioning against Yao et al., Bemula, GateMem, Collaborative
   Memory and Bhatt et al.; add them to the comparison table.
6. Add Guard (`guard/`, `results/guard/`) as the real-time evidence for read-time enforcement:
   0/200 stale reads for the epoch with no consumer against 200/200 for an eager flush. It is in
   the README and not in the paper.
7. Limitations: remove what tiers 1 and 2 measure; keep the single retrieval stack, simulated time,
   attacker strength and the fixed-trace assumption of the never-granted world.

## 7. Venue

The package after tiers 1 and 2 fits *Computers & Security* or *IEEE TDSC*; *IEEE TIFS* is a
stretch that would want the platform audit of §3. Whatever the venue, post an arXiv preprint as soon
as the tier 1 numbers are in: three neighbouring preprints appeared between September and
October 2026.
