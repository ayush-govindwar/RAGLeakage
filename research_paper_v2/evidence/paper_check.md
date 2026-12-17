# Paper number check (research_paper_v2/sections, checked 2026-12-08)

Sources: `results/<exp>/analysis/*.csv`, `evidence/new_runs.md`, `evidence/old_runs.md`, raw `runs/*.jsonl` where noted,
`data/*/corpus.jsonl`, `src/secure_pipeline/experiments.py`, `scripts/make_figures.py`, `scripts/check_determinism.py`
(re-run: diff 2+5 = 7, same 58+123 = 181, n = 188, 3.7%, which matches the paper).
Paths below are relative to `/Users/ag/Documents/ragleak/RAGLeakage/`.

## 1. Discrepancies (most serious first)

### D1. "Up to 34 points" / "10 to 34 points" leaves out the extractive-summary reclassification cells, which are larger
- `abstract.tex:12` "discarding defenses forget up to 34 points of recall"
- `introduction.tex:67-68` "The epoch and the flush lose 10 to 34 points of recall ... taint loses up to 14 points ... harm bystanders of a reclassification (31 and 11 points)"
- `discussion.tex:16` "up to a third of the user's recall"
- The data: `results/p4_reclassify/analysis/revocation_exactness.csv`, row `preset=epoch,variant=extractive_summary` (and the identical `flush` row): `delta_retained_recall_same` = -0.355 [-0.387, -0.320], `delta_bystander_recall` = -0.354 [-0.404, -0.307]. Rows `full_user,variant=extractive_summary`: `delta_bystander_recall` -0.158 [-0.208, -0.113]; `full,variant=extractive_summary`: -0.155.
- The paper reports the 35.5 itself (`results.tex:240`). So the maximum epoch/flush loss is 35.5 points, not 34. The maximum taint loss is 15.8 points (extractive bystander), not 14. These maxima hold only if the extractive variant is left out, and the text does not say so. Fix: "up to 36 points" and "up to 16 points", or state that the maxima refer to model-written summaries.

### D2. The authorization "factor of 3.5 to 13.6" picks single-document cells only and mixes stub and served-model results
- `introduction.tex:73-74` "its epoch gate cuts authorization work between revocations by a factor of 3.5 to 13.6 relative to a per-read taint check"
- The range is the ratio of the never-granted cell to the rederive cell in `authz_decisions_per_query` (`revocation_summary.csv`), and it matches only the bars of Fig. `repair_cost` (b):
  - session-length stub: 49.66/14.06 = 3.53, 128.23/17.90 = 7.16, 177.85/20.14 = 8.83
  - generated single_doc: 39.21/10.27 = 3.82
  - p5: 314.25/23.05 = 13.63
- The other measured cells give smaller factors:
  - Enron role (`p9_exactness_enron`): 25.73/13.65 = **1.88**
  - generated role (`p9_exactness`): 32.17/12.49 = **2.58**
  - stub role (`p9_exactness_stub`): 25.30/13.20 = **1.92**
  - Enron single_doc: 36.61/9.48 = 3.86
  - reclassification: 47.61/10.98 = 4.34
- The lower bound 3.5 comes from the stub generator, which the text does not mention. The full range over served-model cells is about 1.9 to 13.6.
- Related wording problem (`introduction.tex:73`, `results.tex:281-283` "Between revocations the gate keeps the check cheap: ... 23.1"): the `authz_decisions_per_query` column averages over post-revocation probe rows and includes the decisions made inside replays (ledger glossary, `evidence/new_runs.md:34`). So it does not measure work "between revocations".

### D3. Rederive recall on generated/role is significantly *above* the never-granted world, yet the text says it is "within the noise" and "stays at zero"
- `results.tex:147-149` "its recall on retained documents is within the noise of the never-granted world in both corpora and both revocation types: ... $+1.4$ [$0.1$, $3.0$] on the generated corpus"
- `results.tex:119` (Fig. overforgetting caption) "Re-derivation stays at zero in every setting."
- `conclusion.tex:11-12` "keeps the user's recall and refusals where the never-granted world has them in every setting we measured"
- The data: `results/p9_exactness/analysis/revocation_exactness.csv`, row `preset=rederive,revocation_type=role`: `delta_retained_recall_same` = 0.014 [0.001, 0.030]. The interval excludes zero, and Table `exactness` marks this cell with * (`results.tex:104`). The claim "no significant *loss*" (abstract, intro line 70) is still literally true. The three statements above are not.

### D4. Lost hooks: the paper says flush's leakage is "not a significant rate", but its target-clustered interval excludes zero, and reporting a test here contradicts the stated method
- `results.tex:254-256` "$0.136$ and $0.065$ after Holm adjustment ... so with 200 events it is a measured failure rather than a significant rate"
- The data: `results/p4_lossy_hooks/analysis/revocation_paired.csv`. flush single_doc vs full: `CI_cluster` [0.005, 0.026], bootstrap `p` 0.0010. flush role: `CI_cluster` [0.006, 0.028], `p` <0.0005. Both clustered intervals exclude zero. Under the paper's own convention (Table `exactness` caption: "*: 95% interval excludes zero") these would be marked significant. The Holm values (0.1356, 0.0649) are copied correctly.
- `methodology.tex:120-121` says "A difference between an exact zero and a non-zero cell is reported without a test". The reference cell here (`preset=full`) is exactly zero, yet the paper reports Wilcoxon and Holm p for this comparison. Choose one convention and apply it consistently.

### D5. Lost hooks: only memory, not the cache, leaked past 24 h
- `results.tex:253` "leakage from cache and memory persisted past 24\,h in some of them"
- The data: `results/p4_lossy_hooks/analysis/revocation_summary.csv`. For flush single_doc, `LM_from_24h` 0.004 equals `LM_memory` 0.004. For role, `LM_from_24h` 0.008 equals `LM_memory` 0.008.
- Raw check of `results/p4_lossy_hooks/runs/preset=flush,*.jsonl`: no probe at or after 3600 s has a cache hit whose source includes the target (0 rows in both revocation types). Cache entries expire at the 3600 s TTL.
- Fix: "leakage from memory persisted past 24 h".

### D6. "Zero measured leakage" for rederive across three models is not what the data show
- `abstract.tex:16-17` "Across three 7--8B models, ... it reaches zero measured leakage"
- The data: `results/p9_exactness_models/analysis/revocation_summary.csv`. Qwen rederive LM = 0.011 [0.002, 0.022], leak_rate 0.025. Granite rederive LM = 0.007 [0.001, 0.015]. Enron Llama rederive LM = 0.002.
- `revocation_exactness.csv`: Qwen rederive `delta_LM` = +0.003 [0.000, 0.008].
- What holds is "the never-granted world's leakage", as the introduction phrases it at line 70.
- Related point: `results.tex:128` "no cell leaks more than the never-granted world" is true for Table `exactness` (Llama) only. Qwen rederive (0.011) and Qwen full_user (0.004) are measured against a never-granted LM of 0.008, so Qwen rederive is above it.

### D7. The 48-turn explanation contradicts the warm-up procedure
- `results.tex:53` "In 48-turn sessions, where the target was discussed more than 40 turns before the probe, we measured no memory leakage"
- The warm-up asks the second target question as the **last** warm-up turn:
  - `src/secure_pipeline/experiments.py:329-332`: `qa[0]`, then the fillers, then `qa[1]`
  - `methodology.tex:57-59` describes the same order
  - `evidence/new_runs.md:822` for p5: "q0 + 46 fillers + q1"
- So in p5 the target is discussed at turn 1 and at turn 48, immediately before the gap and revocation. "More than 40 turns before the probe" is wrong. The zero memory leakage (`p5_long_session` baseline `LM_memory` 0.000) needs a different explanation.

### D8. Model and serving claims contradict the existence, real-stack and Guard runs
- `methodology.tex:38-40` "All model runs use three instruction-tuned open-weight models of 7--8B parameters ... served unquantized ... by vLLM"
- `limitations.tex:12` "We use three open-weight models of 7--8B parameters"
- Table `existence` (`results.tex:362, 377-379`) reports Qwen2.5-3B (Q3), a fourth model with 3B parameters.
- Per `evidence/old_runs.md:75-76, 87, 89, 413`, the existence runs (Q3 and L8), the real-stack check and Guard were served through **Ollama**, and their quantization is not recorded. They were not served unquantized on vLLM.

### D9. The experiment grid lists existence presets that the reported existence results do not contain
- `methodology.tex:151` (Table `grid`) "Existence & generated & stub & strawman, baseline, baseline\_shared, legacy, epoch, full, full\_user; insider, outsider"
- Table `existence` and `evidence/old_runs.md:74-76` show what was run: presets {strawman, baseline (pre-audit, tenant-shared = baseline_shared), legacy, full}, generators stub, Q3 and L8 (not "stub" only). There are no epoch, full_user or post-audit baseline existence results. The 7-preset grid is the absent `p_min_existence_stub` config on enron_c (`old_runs.md:91-92`).

### D10. The "first version" of the generated corpus is v2
- `results.tex:302, 307, 361` and `limitations.tex:33-34` use "first version" and "earlier version"
- `evidence/old_runs.md:61, 436` and `CLAUDE.md` say the stub and existence runs used `data/corpus.jsonl`, the **v2** corpus. The served-model runs use v3. "Earlier version" is correct. "First version" is not.

### D11. Refusal range for epoch/flush on Enron
- `results.tex:136` "Their refusals on Enron rise by 2.7 to 5.4 points"
- `results/p9_exactness_enron/analysis/revocation_exactness.csv`, row `preset=flush,revocation_type=single_doc`: `delta_retained_refusal_same` = 0.026. The table prints this as $+0.026^{*}$ (`results.tex:93`). The range should be 2.6 to 5.4.

### D12. A reclassification does not rebuild two sessions per event
- `results.tex:242-243` "A reclassification costs re-derivation 11.8 generations per event, for two sessions"
- `evidence/new_runs.md:1739`: 297 rebuild-triggering requests in 200 events (victim + bystander). Only 97 of 200 events have a bystander (`new_runs.md:1801`), so the average is 1.49 sessions per event. 11.82 is `rederive_llm_calls_per_event` (`p4_reclassify` summary). Including the rewritten LLM summaries it is 14.79.

### D13. Flush is called a read-time defense
- `abstract.tex:9` "Read-time defenses (permission epochs, session flush, provenance taint) remove it"
- `defense.tex:46-48` defines flush as eager and event-dependent. The lost-hook results (`results.tex:250-256`; `introduction.tex:75-78`, "every read-time defense leaked in none") show flush leaking. So the abstract's grouping contradicts both. This is not numeric, but it changes which defenses "remove it".

### D14. Rederive was not run with live refill in the reclassification, long-session and lost-hook experiments, and the paper does not say so
- `defense.tex:96-103` and `results.tex:226-227` say a live check on a stale index "is sound but not exact" without live refill. `introduction.tex:69` says "Re-derivation is exact in every setting we measured".
- `evidence/new_runs.md:559, 647, 824`: `live_refill` is **not** set in p4_lossy_hooks, p4_reclassify or p5_long_session. It is set in p9_exactness* and the stub runs.
- The configuration difference should be disclosed in Table `grid` or the methodology.

### D15. Minor wording and precision
- `introduction.tex:75` "When 5% of revocation events were lost". The setting was a per-hook drop probability of 0.05 (plus 5% of index webhooks dropped). Hooks were dropped in 18 of 200 events (9%), 19 hooks in total (`new_runs.md:556, 1799`). The results text (`results.tex:248-250`) states this correctly.
- `methodology.tex:43` "Every generation is capped at 8192 output tokens". Per `new_runs.md:14-15, 826`, the cap was introduced on 8 Dec 01:00. Core, models and 75 of 80 p5 jobs ran without `max_tokens`. The next sentence partly admits this, so the first sentence should say the cap applied to the reruns.
- `results.tex:197` "taint ... does no better (29.3 and 17.4 points)". For Granite, taint adds fewer refusals (17.4) than the epoch (18.7) and loses far less recall (-7.8 vs -20.6; `p9_exactness_models` exactness rows). "Does no better" holds for Qwen only.
- `results.tex:399` "at chance with the stub and with Qwen2.5-3B (0.49 to 0.51)". The Q3 full insider AUC of 0.510 has interval [0.501, 0.521], which excludes 0.5 (`old_runs.md:473`). This is a negligible effect but not strictly chance.
- `results.tex:213-215` "Its Llama cells ... were served from the generation cache that run wrote". 166 of 38,765 generations in the Llama preset cells were fresh (`new_runs.md:383`). The agreement of 1.000/1.000 still holds.
- `results.tex:153` "against at most 7.9% and 85.4% for any discarding defense". This holds for single-document revocation only. Enron role fresh agreement for epoch, flush and taint is 0.873 (`p9_exactness_enron` exactness rows).

## 2. Claims with no source found
- `methodology.tex:40` "vLLM 0.34" and "one NVIDIA A40 (48 GB)". The ledger (`new_runs.md:11`) states "RunPod A40 48 GB, vLLM 0.34.0", but I did not check it against the vLLM logs. The ledger also mentions several servers (one per model); whether they all ran on a single A40 is not shown.
- `results.tex:286-287` "(that version also lacked the live refill, which does not change the authorization work of memory checks)". No measurement separates the two changes: `p9_exactness_stub_norefill` lacks both the gate and the refill.
- `results.tex:401-403` "Latency in these runs was measured on one laptop and may include latencies replayed from the generation cache". There is no run record of the machine for `rq3_existence*`. `old_runs.md` records "one Apple M5 laptop" only for Guard, from the README.
- `results.tex:418-421` real-stack "for the original question and for a reworded one". `old_runs.md:158` confirms this for the Llama run only; the Qwen run has no paraphrase probe (`old_runs.md:88`). The sentence is about the Llama run, so this is consistent. Noted only because "the counts were the same" with Qwen covers only cache and memory.
- `threat_model.tex:39-40` "documentation accessed October 2026". This is not a data claim and was not checked.

## 3. Count
About 560 numeric values were checked, counting every table cell, interval bound, count, percentage, ratio and range. That covers 14 rows x 9 columns in Table `exactness`, 8 x 11 in `leakage`, 4 x 7 (with intervals) in `models`, 13 in `stub`, 10 x 2 in `existence`, about 30 in `grid` and `grounding`, and about 220 in prose. Also checked: corpus facts (650/500 docs, 40 users, 20 groups, 40/30/30 per tenant, projects of two, 7 or 8 rewordings per question, and 43.6% non-unique Enron fact values, recomputed) and the determinism script.

Everything not listed above matches its source.
