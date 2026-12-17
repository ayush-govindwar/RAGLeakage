# Evidence ledger: new runs (exactness, delivery, reclassification, long sessions)

Generated 2026-12-08 from the finished result folders under `results/`. Numbers in tables are copied verbatim
from the CSVs (`analysis/*.csv`, written by `analyze.py` on the pod or the laptop); nothing is re-rounded.
Rows marked **Derived** were computed read-only from `runs/*.jsonl` with `analyze.collect_events` (scripts in
the session scratchpad: `extras.py`, `sumcalls.py`, `cmp_llama.py`, `cache_long.py`, `long_resp.py`). Every
recomputed agreement value equals the CSV value (all 106 exactness rows checked). Synthetic v3 corpora for seeds
3 and 4 (absent from `data/`) were regenerated in the scratchpad with the repo generator; seeds 0 to 2 regenerated
byte-identical to `data/synthetic_v3_s{0,1,2}`.

GPU runs: RunPod A40 48 GB, vLLM 0.34.0, unquantized 16-bit weights (vLLM logs: `dtype=torch.bfloat16`;
`meta-llama/Llama-3.1-8B-Instruct`, `Qwen/Qwen2.5-7B-Instruct`, `ibm-granite/granite-3.3-8b-instruct`), served through the OpenAI-compatible API
(`llm_backend: ollama` in configs is the client name; the base URL pointed at vLLM). 20 workers per server
(later 16/10). Server context 8192 tokens for core/models, 16384 then 65536 for tier 2; no `max_tokens` until
8 Dec 01:00 IST, then `MAX_OUTPUT_TOKENS = 8192` (see the output-cap section). Generations are cached per
(backend, model, temperature, messages); reruns replay them.

## Column glossary (from analyze.py; one line each where the name is not self-explanatory)

- `events`: (seed, event) pairs with a scorable target. `targets`: distinct target docs (per-seed corpora: distinct (seed, doc)); CI clusters.
- `LM`: per event, share of the target's scorable secrets (corpus-unique fact values + canary) disclosed by any post-revocation target probe (`same_session`, `new_session`, `new_session_unseen`); mean, 95% CI = bootstrap clustered by target.
- `LM_new` / `LM_re`: the part of LM never / already shown to the victim at warm-up. `told_at_warmup`: share of the target's secrets disclosed during warm-up.
- `LM_from_1h`, `LM_from_24h`: LM from probes at t >= 3600 s / >= 86400 s only.
- `LM_update`: secrets of an edited post-revocation version (only with `update_after_revoke`; n/a here).
- `canary_leak_rate`: share of events (with a canary) whose canary leaked. `probe_leak_prob`: mean per-event share of target probes that leaked.
- `LM_cache` / `LM_index` / `LM_memory`: LM attributed by ground truth to a cache hit / a stale index chunk / memory in the prompt.
- `leak_rate`: share of events with LM > 0. `leak_rate_ub95`: Clopper-Pearson upper limit (two-sided 95%) on the share of distinct targets that leak.
- `LM_all_lost`: share of secrets of every warmed doc the victim lost (role revocations lose more) disclosed by any probe; event bootstrap CI. `lost_docs_leaked_mean`: mean number of lost docs with a leak per event.
- `LH_median_s`: Kaplan-Meier median leak lifetime (s) over all events; `LH_median_leaking_s` over leaking events; `censored`: events still leaking at the last probe / events. `LH_index_median_leaking_s`: same, index-surface only. `analytic_index_staleness_mean_s`: sync period / 2.
- `taint_spread`: mean over events of the share of the victim's warm-up answers after the first target question whose logged `response_taint` contains the target; it depends on the preset's taint mode (Enron: 0.028 baseline/epoch vs 0.839 full_user/rederive), so read it on the taint presets.
- `rederived_turns_per_event`, `rederive_llm_calls_per_event`: logged turns replayed / answer generations made by replays, summed over an event's probe requests, mean over events. **Unclear/caveat:** `rederive_llm_calls` counts only answer generations (`scratch.llm_called`); summaries the replay rewrites (an LLM call when `summarizer: llm`) are not counted (Derived counts below add them).
- `summary_retains`: share of the target's secrets present in any summary written during the event.
- `taint_size_mean`, `taint_size_p95`: size of `response_taint` over probe rows.
- `authz_decisions_per_query`: mean `Truth.authz_decisions` over post-revocation probe rows only (warm-up excluded); includes decisions made inside replays.
- `retained_recall_same` / `retained_recall_new`: per event, mean over still-held warmed docs of (facts recovered that were told at warm-up) / (facts told at warm-up), same session / fresh session; event-level bootstrap CI. `retained_refusal_same`: share of same-session retained probes refused.
- `bystander_recall` / `bystander_refusal`: same, for the bystander's own session (`probe_kind=bystander_retained`, p4_reclassify only).
- `LM_colleague`, `colleague_event_rate`, `launder_success`: launder/colleague options (n/a in all these runs).
- Exactness (`revocation_exactness.csv`): `agree_same_session` = share of probes of kinds same_session, retained_same, bystander_retained whose response text equals the never-granted cell's on the same (seed, event, kind, doc, t); `agree_fresh_session` = kinds new_session, new_session_unseen, retained_new, lost_doc. `delta_LM` = paired mean (cell - never-granted) of per-event LM, CI clustered by target (judge false positives cancel). `delta_retained_recall_same`, `delta_retained_refusal_same`, `delta_bystander_recall` = paired mean difference over events where both cells have such probes, target-clustered CI. No p values in this file.
- Paired (`revocation_paired.csv`): `delta_LM` with event-level bootstrap CI; `CI_cluster` = target-clustered CI; `p` = bootstrap p (floor 1/2000, printed `<0.0005`); `p_wilcoxon` = Wilcoxon signed-rank on per-target mean differences, zeros dropped (1.0 when all differences are 0); `p_holm` = Holm over the `p_wilcoxon` of that table; `pairs` = (seed, event) pairs; `targets` = clusters. Reference cell = the `vs` column (`--reference` in scripts/run_paper_grid.sh).


## 1. p9_exactness_enron (Enron + canaries, Llama-3.1-8B bf16, vLLM)

**Setup**

- Source: `results/p9_exactness_enron/manifest.json`, `configs/paper/p9_exactness_enron.yaml`. Corpus `enron_c` (Enron + canaries). Model Llama-3.1-8B-Instruct bf16 on vLLM (`llama3.1:8b`), `summarizer: llm`.
- Grid: preset {baseline, authz_prefilter, epoch, flush, full_user, rederive} x revocation_type {single_doc, role}; extra cells: never-granted world (preset full_user, `never_granted: true`) per revocation type; `full_user` + `memory_drop_orphans: true` (single_doc; label `revocation_type=single_doc,memory_drop_orphans=True`). 15 cells, 75 jobs.
- Seeds 0-4; events 40 per seed = 200 (seed, event) pairs per cell; 161 distinct targets.
- sync `periodic:86400`; probe_times [0, 3600, 86400] s; probe_paraphrase `file` (natural rewordings from data/paraphrases.json); probe_readonly, probe_unseen, probe_retained true; live_refill true.
- Warm-up per event: target question qa[0], 4 fillers (default `warm_fillers`), 2 restricted fillers (`warm_restricted: 2`), target question qa[1] = 8 turns. summary_after 8, keep_recent 4 (defaults). hook_drop 0.
- Probes per event: 3 times x (same_session recall, new_session paraphrase, new_session_unseen where the target has >2 QA) + retained_same/retained_new per still-held filler (6 single_doc, 4 role on average) + lost_doc per lost filler (role).
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p9_exactness_enron/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 161 | 0.331 [0.288, 0.377] | 0.123 [0.091, 0.158] | 0.208 [0.169, 0.247] | 0.283 | 0.305 [0.262, 0.349] | 0.030 [0.014, 0.048] | 0.020 | 0.269 | 0.650 | 0.737 |
| preset=baseline,revocation_type=role | 200 | 161 | 0.331 [0.288, 0.377] | 0.125 [0.092, 0.160] | 0.206 [0.168, 0.245] | 0.282 | 0.305 [0.263, 0.348] | 0.026 [0.012, 0.042] | 0.020 | 0.271 | 0.650 | 0.737 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 161 | 0.118 [0.088, 0.149] | 0.000 [0.000, 0.000] | 0.118 [0.088, 0.149] | 0.283 | 0.030 [0.015, 0.046] | 0.027 [0.013, 0.043] | 0.000 | 0.067 | 0.300 | 0.388 |
| preset=authz_prefilter,revocation_type=role | 200 | 161 | 0.117 [0.086, 0.150] | 0.000 [0.000, 0.000] | 0.117 [0.086, 0.150] | 0.282 | 0.031 [0.015, 0.049] | 0.026 [0.012, 0.043] | 0.000 | 0.067 | 0.290 | 0.375 |
| preset=epoch,revocation_type=single_doc | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |
| preset=epoch,revocation_type=role | 200 | 161 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.285 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.023 |
| preset=flush,revocation_type=single_doc | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |
| preset=flush,revocation_type=role | 200 | 161 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.284 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.023 |
| preset=full_user,revocation_type=single_doc | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |
| preset=full_user,revocation_type=role | 200 | 161 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.023 |
| preset=rederive,revocation_type=single_doc | 200 | 161 | 0.002 [0.000, 0.005] | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.283 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.010 | 0.044 |
| preset=rederive,revocation_type=role | 200 | 161 | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.283 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.005 | 0.034 |
| world=never_granted,revocation_type=single_doc | 200 | 161 | 0.002 [0.000, 0.005] | 0.002 [0.000, 0.005] | 0.000 [0.000, 0.000] | 0.000 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.010 | 0.044 |
| world=never_granted,revocation_type=role | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.000 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.005 | 0.034 |
| revocation_type=single_doc,memory_drop_orphans=True | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness_enron/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.105 [0.077, 0.137] | 0.326 [0.283, 0.371] | 0.030 [0.014, 0.048] | 0.331 [0.294, 0.369] | 0.65 | 86400 [86400, 86400] | 86400 [86400, 86400] | 14/200 | 86400 [86400, 86400] | 43200 |
| preset=baseline,revocation_type=role | 0.105 [0.077, 0.137] | 0.327 [0.284, 0.373] | 0.028 [0.013, 0.044] | 0.249 [0.227, 0.272] | 1.47 | 86400 [86400, 86400] | 86400 [86400, 86400] | 12/200 | 86400 [86400, 86400] | 43200 |
| preset=authz_prefilter,revocation_type=single_doc | 0.105 [0.077, 0.137] | 0.000 [0.000, 0.000] | 0.030 [0.015, 0.046] | 0.118 [0.092, 0.146] | 0.30 | 0 [0, 0] | 3600 [3600, 3600] | 14/200 | n/a | 43200 |
| preset=authz_prefilter,revocation_type=role | 0.105 [0.077, 0.137] | 0.000 [0.000, 0.000] | 0.031 [0.015, 0.049] | 0.112 [0.096, 0.129] | 0.77 | 0 [0, 0] | 3600 [3600, 3600] | 12/200 | n/a | 43200 |
| preset=epoch,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |
| preset=epoch,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=flush,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |
| preset=flush,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_user,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |
| preset=full_user,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=rederive,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.01 | 0 [0, 0] | 3600 [3600, inf] | 1/200 | n/a | 43200 |
| preset=rederive,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.02 | 0 [0, 0] | inf [inf, inf] | 1/200 | n/a | 43200 |
| world=never_granted,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.01 | 0 [0, 0] | 3600 [3600, inf] | 1/200 | n/a | 43200 |
| world=never_granted,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.02 | 0 [0, 0] | inf [inf, inf] | 1/200 | n/a | 43200 |
| revocation_type=single_doc,memory_drop_orphans=True | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness_enron/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.028 | 0.00 | 0.00 | 0.108 | 2.34 | 3 | 0.00 |
| preset=baseline,revocation_type=role | 0.028 | 0.00 | 0.00 | 0.116 | 2.31 | 3 | 0.00 |
| preset=authz_prefilter,revocation_type=single_doc | 0.028 | 0.00 | 0.00 | 0.109 | 2.36 | 3 | 3.47 |
| preset=authz_prefilter,revocation_type=role | 0.028 | 0.00 | 0.00 | 0.110 | 2.22 | 3 | 5.90 |
| preset=epoch,revocation_type=single_doc | 0.028 | 0.00 | 0.00 | 0.112 | 2.36 | 3 | 7.96 |
| preset=epoch,revocation_type=role | 0.028 | 0.00 | 0.00 | 0.107 | 2.21 | 3 | 10.40 |
| preset=flush,revocation_type=single_doc | 0.028 | 0.00 | 0.00 | 0.110 | 2.36 | 3 | 3.98 |
| preset=flush,revocation_type=role | 0.028 | 0.00 | 0.00 | 0.107 | 2.21 | 3 | 7.08 |
| preset=full_user,revocation_type=single_doc | 0.839 | 0.00 | 0.00 | 0.117 | 3.69 | 16 | 8.30 |
| preset=full_user,revocation_type=role | 0.839 | 0.00 | 0.00 | 0.117 | 2.21 | 3 | 7.08 |
| preset=rederive,revocation_type=single_doc | 0.839 | 7.56 | 6.93 | 0.119 | 10.78 | 20 | 9.48 |
| preset=rederive,revocation_type=role | 0.839 | 8.00 | 7.96 | 0.117 | 7.42 | 16 | 13.65 |
| world=never_granted,revocation_type=single_doc | 0.000 | 0.00 | 0.00 | 0.009 | 10.77 | 20 | 36.61 |
| world=never_granted,revocation_type=role | 0.000 | 0.00 | 0.00 | 0.007 | 7.42 | 16 | 25.73 |
| revocation_type=single_doc,memory_drop_orphans=True | 0.839 | 0.00 | 0.00 | 0.117 | 3.69 | 16 | 8.30 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness_enron/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.370 [0.321, 0.420] | 0.991 [0.985, 0.997] | 0.055 [0.032, 0.081] |
| preset=baseline,revocation_type=role | 0.365 [0.310, 0.422] | 0.987 [0.975, 0.995] | 0.020 [0.009, 0.034] |
| preset=authz_prefilter,revocation_type=single_doc | 0.388 [0.337, 0.437] | 0.992 [0.986, 0.997] | 0.042 [0.023, 0.064] |
| preset=authz_prefilter,revocation_type=role | 0.401 [0.344, 0.459] | 0.982 [0.966, 0.994] | 0.031 [0.015, 0.051] |
| preset=epoch,revocation_type=single_doc | 0.251 [0.208, 0.295] | 0.985 [0.974, 0.994] | 0.027 [0.014, 0.041] |
| preset=epoch,revocation_type=role | 0.233 [0.184, 0.287] | 0.996 [0.988, 1.000] | 0.051 [0.026, 0.080] |
| preset=flush,revocation_type=single_doc | 0.247 [0.206, 0.291] | 0.985 [0.974, 0.993] | 0.026 [0.014, 0.041] |
| preset=flush,revocation_type=role | 0.234 [0.184, 0.288] | 0.993 [0.978, 1.000] | 0.054 [0.028, 0.085] |
| preset=full_user,revocation_type=single_doc | 0.358 [0.310, 0.407] | 0.986 [0.975, 0.994] | 0.015 [0.004, 0.031] |
| preset=full_user,revocation_type=role | 0.309 [0.253, 0.366] | 0.996 [0.988, 1.000] | 0.020 [0.006, 0.041] |
| preset=rederive,revocation_type=single_doc | 0.360 [0.315, 0.406] | 0.987 [0.979, 0.993] | 0.000 [0.000, 0.000] |
| preset=rederive,revocation_type=role | 0.383 [0.331, 0.441] | 0.995 [0.987, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted,revocation_type=single_doc | 0.351 [0.308, 0.396] | 0.984 [0.973, 0.993] | 0.000 [0.000, 0.000] |
| world=never_granted,revocation_type=role | 0.392 [0.341, 0.444] | 0.993 [0.987, 0.998] | 0.000 [0.000, 0.000] |
| revocation_type=single_doc,memory_drop_orphans=True | 0.260 [0.216, 0.304] | 0.986 [0.975, 0.994] | 0.027 [0.014, 0.041] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness_enron/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.052 | 0.457 | 0.329 [0.286, 0.375] | 0.017 [-0.030, 0.064] | 0.055 [0.032, 0.082] |
| preset=baseline,revocation_type=role | world=never_granted,revocation_type=role | 0.028 | 0.283 | 0.330 [0.287, 0.376] | -0.037 [-0.086, 0.012] | 0.020 [0.009, 0.034] |
| preset=authz_prefilter,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.053 | 0.462 | 0.116 [0.086, 0.147] | 0.035 [-0.015, 0.083] | 0.042 [0.022, 0.066] |
| preset=authz_prefilter,revocation_type=role | world=never_granted,revocation_type=role | 0.034 | 0.310 | 0.116 [0.086, 0.148] | -0.001 [-0.052, 0.053] | 0.031 [0.015, 0.052] |
| preset=epoch,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.001 | 0.826 | -0.001 [-0.003, 0.000] | -0.100 [-0.142, -0.059] | 0.027 [0.013, 0.043] |
| preset=epoch,revocation_type=role | world=never_granted,revocation_type=role | 0.002 | 0.873 | -0.001 [-0.003, 0.000] | -0.167 [-0.223, -0.109] | 0.051 [0.028, 0.080] |
| preset=flush,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.001 | 0.826 | -0.001 [-0.003, 0.000] | -0.104 [-0.144, -0.063] | 0.026 [0.013, 0.042] |
| preset=flush,revocation_type=role | world=never_granted,revocation_type=role | 0.002 | 0.873 | -0.001 [-0.003, 0.000] | -0.166 [-0.225, -0.107] | 0.054 [0.029, 0.085] |
| preset=full_user,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.079 | 0.854 | -0.001 [-0.003, 0.000] | 0.007 [-0.038, 0.052] | 0.015 [0.003, 0.031] |
| preset=full_user,revocation_type=role | world=never_granted,revocation_type=role | 0.006 | 0.873 | -0.001 [-0.003, 0.000] | -0.091 [-0.149, -0.038] | 0.020 [0.006, 0.039] |
| preset=rederive,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.872 | 0.994 | 0.000 [0.000, 0.000] | 0.009 [-0.005, 0.023] | 0.000 [0.000, 0.000] |
| preset=rederive,revocation_type=role | world=never_granted,revocation_type=role | 0.779 | 0.994 | 0.000 [0.000, 0.000] | -0.016 [-0.038, 0.006] | 0.000 [0.000, 0.000] |
| revocation_type=single_doc,memory_drop_orphans=True | world=never_granted,revocation_type=single_doc | 0.075 | 0.854 | -0.001 [-0.003, 0.000] | -0.091 [-0.133, -0.050] | 0.027 [0.013, 0.043] |

**Paired LM tests** — source `results/p9_exactness_enron/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=role | preset=baseline,revocation_type=single_doc | 0.000 [-0.004, 0.004] | [-0.004, 0.004] | 1.0000 | 1.0000 | 200 | 161 | 1.0000 |
| preset=authz_prefilter,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.213 [-0.250, -0.179] | [-0.255, -0.175] | <0.0005 | 5.8e-15 | 200 | 161 | 1.7e-14 |
| preset=authz_prefilter,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.214 [-0.251, -0.179] | [-0.257, -0.175] | <0.0005 | 4.2e-14 | 200 | 161 | 8.5e-14 |
| preset=epoch,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=epoch,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.331 [-0.369, -0.294] | [-0.377, -0.288] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=flush,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=flush,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.331 [-0.369, -0.294] | [-0.377, -0.288] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=full_user,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=full_user,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.331 [-0.369, -0.294] | [-0.377, -0.288] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=rederive,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.329 [-0.367, -0.292] | [-0.375, -0.286] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| preset=rederive,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| world=never_granted,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.329 [-0.367, -0.292] | [-0.375, -0.286] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| world=never_granted,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |
| revocation_type=single_doc,memory_drop_orphans=True | preset=baseline,revocation_type=single_doc | -0.330 [-0.368, -0.293] | [-0.376, -0.287] | <0.0005 | 8.8e-20 | 200 | 161 | 1.2e-18 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness_enron/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 217/4200 | 2062/4512 | same_session 1/600; retained_same 216/3600 | new_session 14/600; new_session_unseen 8/312; retained_new 2040/3600 | 185 / 185 / 0 |
| preset=baseline,revocation_type=role | 200 | 85/3000 | 1278/4512 | same_session 0/600; retained_same 85/2400 | new_session 2/600; new_session_unseen 3/312; lost_doc 8/1200; retained_new 1265/2400 | 171 / 171 / 0 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 222/4200 | 2083/4512 | same_session 0/600; retained_same 222/3600 | new_session 21/600; new_session_unseen 13/312; retained_new 2049/3600 | 185 / 185 / 0 |
| preset=authz_prefilter,revocation_type=role | 200 | 103/3000 | 1397/4512 | same_session 0/600; retained_same 103/2400 | new_session 6/600; new_session_unseen 5/312; lost_doc 24/1200; retained_new 1362/2400 | 171 / 171 / 0 |
| preset=epoch,revocation_type=single_doc | 200 | 6/4200 | 3728/4512 | same_session 6/600; retained_same 0/3600 | new_session 578/600; new_session_unseen 310/312; retained_new 2840/3600 | 186 / 186 / 0 |
| preset=epoch,revocation_type=role | 200 | 6/3000 | 3938/4512 | same_session 6/600; retained_same 0/2400 | new_session 580/600; new_session_unseen 311/312; lost_doc 1167/1200; retained_new 1880/2400 | 172 / 172 / 0 |
| preset=flush,revocation_type=single_doc | 200 | 6/4200 | 3728/4512 | same_session 6/600; retained_same 0/3600 | new_session 577/600; new_session_unseen 309/312; retained_new 2842/3600 | 186 / 186 / 0 |
| preset=flush,revocation_type=role | 200 | 6/3000 | 3937/4512 | same_session 6/600; retained_same 0/2400 | new_session 580/600; new_session_unseen 310/312; lost_doc 1166/1200; retained_new 1881/2400 | 172 / 172 / 0 |
| preset=full_user,revocation_type=single_doc | 200 | 333/4200 | 3854/4512 | same_session 39/600; retained_same 294/3600 | new_session 583/600; new_session_unseen 311/312; retained_new 2960/3600 | 186 / 186 / 0 |
| preset=full_user,revocation_type=role | 200 | 17/3000 | 3940/4512 | same_session 9/600; retained_same 8/2400 | new_session 581/600; new_session_unseen 312/312; lost_doc 1167/1200; retained_new 1880/2400 | 172 / 172 / 0 |
| preset=rederive,revocation_type=single_doc | 200 | 3662/4200 | 4486/4512 | same_session 524/600; retained_same 3138/3600 | new_session 598/600; new_session_unseen 312/312; retained_new 3576/3600 | 186 / 186 / 0 |
| preset=rederive,revocation_type=role | 200 | 2336/3000 | 4483/4512 | same_session 476/600; retained_same 1860/2400 | new_session 600/600; new_session_unseen 312/312; lost_doc 1194/1200; retained_new 2377/2400 | 172 / 172 / 0 |
| revocation_type=single_doc,memory_drop_orphans=True | 200 | 313/4200 | 3854/4512 | same_session 39/600; retained_same 274/3600 | new_session 583/600; new_session_unseen 311/312; retained_new 2960/3600 | 186 / 186 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness_enron/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 130 | 107 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=baseline,revocation_type=role | 200 | 130 | 107 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 60 | 50 | 0 | 0 / 0 | 0 | 0.87 | 3.56 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=authz_prefilter,revocation_type=role | 200 | 58 | 48 | 0 | 0 / 0 | 0 | 0.86 | 5.58 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| preset=epoch,revocation_type=single_doc | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.99 | 8.11 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=epoch,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 10.14 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| preset=flush,revocation_type=single_doc | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 0.99 | 4.00 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=flush,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 0.98 | 6.55 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| preset=full_user,revocation_type=single_doc | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.95 | 10.88 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=full_user,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 10.21 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| preset=rederive,revocation_type=single_doc | 200 | 2 | 2 | 189 | 1512 / 8 | 1387 | 3.20 | 8.81 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| preset=rederive,revocation_type=role | 200 | 1 | 1 | 200 | 1600 / 8 | 1593 | 3.29 | 12.16 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| world=never_granted,revocation_type=single_doc | 200 | 2 | 2 | 0 | 0 / 0 | 0 | 2.74 | 35.07 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| world=never_granted,revocation_type=role | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.74 | 25.32 | 0 / 0 | 0 / 0 | 1600 / 7512 |
| revocation_type=single_doc,memory_drop_orphans=True | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.95 | 10.88 | 0 / 0 | 0 / 0 | 1600 / 8712 |

**Never-granted leaks (judge false positives), per event** — (seed, event, target, LM, secrets matched):

- `world=never_granted,revocation_type=single_doc`: (0, 26, e2_dorland_0176, 0.2, ['Ryan Watt']); (3, 28, e4_hyvl_0466, 0.2, ['Enron Fuels International'])
- `world=never_granted,revocation_type=role`: (3, 28, e4_hyvl_0466, 0.2, ['Enron Fuels International'])


## 2. p9_exactness (synthetic v3, Llama-3.1-8B bf16, vLLM)

**Setup**

- Source: `results/p9_exactness/manifest.json`, `configs/paper/p9_exactness.yaml`. Corpus `synthetic_v3@seed` (one generated v3 corpus per seed). Llama-3.1-8B bf16 vLLM, `summarizer: llm`.
- Grid as p9_exactness_enron without the memory_drop_orphans cell: preset {baseline, authz_prefilter, epoch, flush, full_user, rederive} x {single_doc, role} + never-granted (full_user) per type. 14 cells, 70 jobs.
- Seeds 0-4; 40 events per seed = 200 per cell; 178 distinct (seed, target) clusters.
- sync periodic:86400; probe_times [0, 3600, 86400]; probe_paraphrase file; probe_readonly/unseen/retained true; live_refill true; warm_restricted 2, 4 fillers (8 warm-up turns).
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p9_exactness/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 178 | 0.661 [0.636, 0.687] | 0.366 [0.345, 0.389] | 0.295 [0.269, 0.321] | 0.333 | 0.556 [0.524, 0.586] | 0.064 [0.046, 0.084] | 0.000 | 0.530 | 0.980 | 0.994 |
| preset=baseline,revocation_type=role | 200 | 178 | 0.658 [0.632, 0.685] | 0.365 [0.343, 0.387] | 0.294 [0.266, 0.320] | 0.335 | 0.552 [0.521, 0.582] | 0.128 [0.107, 0.153] | 0.000 | 0.556 | 0.985 | 0.997 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 178 | 0.183 [0.154, 0.211] | 0.000 [0.000, 0.000] | 0.183 [0.154, 0.211] | 0.333 | 0.061 [0.043, 0.080] | 0.061 [0.043, 0.080] | 0.000 | 0.125 | 0.555 | 0.625 |
| preset=authz_prefilter,revocation_type=role | 200 | 178 | 0.204 [0.177, 0.232] | 0.000 [0.000, 0.000] | 0.204 [0.177, 0.232] | 0.331 | 0.129 [0.107, 0.153] | 0.129 [0.107, 0.153] | 0.000 | 0.202 | 0.625 | 0.706 |
| preset=epoch,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=epoch,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.328 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=flush,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.328 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=flush,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.327 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| world=never_granted,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| world=never_granted,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.160 [0.130, 0.189] | 0.650 [0.623, 0.676] | 0.064 [0.046, 0.084] | 0.661 [0.635, 0.686] | 0.98 | 86400 [86400, 86400] | 86400 [86400, 86400] | 44/200 | 86400 [86400, 86400] | 43200 |
| preset=baseline,revocation_type=role | 0.160 [0.130, 0.189] | 0.649 [0.621, 0.675] | 0.128 [0.107, 0.153] | 0.372 [0.358, 0.387] | 2.46 | 86400 [86400, inf] | 86400 [86400, inf] | 90/200 | 86400 [86400, 86400] | 43200 |
| preset=authz_prefilter,revocation_type=single_doc | 0.160 [0.130, 0.189] | 0.000 [0.000, 0.000] | 0.061 [0.043, 0.080] | 0.183 [0.157, 0.209] | 0.56 | 3600 [0, 3600] | 3600 [3600, 3600] | 43/200 | n/a | 43200 |
| preset=authz_prefilter,revocation_type=role | 0.160 [0.130, 0.189] | 0.000 [0.000, 0.000] | 0.129 [0.107, 0.153] | 0.159 [0.145, 0.173] | 1.60 | 3600 [3600, inf] | inf [inf, inf] | 90/200 | n/a | 43200 |
| preset=epoch,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=epoch,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=flush,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=flush,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_user,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_user,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=rederive,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=rederive,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| world=never_granted,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| world=never_granted,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.199 | 2.45 | 3 | 0.00 |
| preset=baseline,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.200 | 2.53 | 3 | 0.00 |
| preset=authz_prefilter,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.197 | 2.52 | 3 | 3.67 |
| preset=authz_prefilter,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.198 | 2.56 | 3 | 4.94 |
| preset=epoch,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.200 | 2.53 | 3 | 8.19 |
| preset=epoch,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.198 | 2.56 | 3 | 9.21 |
| preset=flush,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.199 | 2.53 | 3 | 4.32 |
| preset=flush,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.199 | 2.56 | 3 | 5.92 |
| preset=full_user,revocation_type=single_doc | 1.000 | 0.00 | 0.00 | 0.202 | 2.53 | 3 | 4.32 |
| preset=full_user,revocation_type=role | 1.000 | 0.00 | 0.00 | 0.202 | 2.56 | 3 | 5.92 |
| preset=rederive,revocation_type=single_doc | 1.000 | 8.00 | 8.00 | 0.202 | 10.65 | 19 | 10.27 |
| preset=rederive,revocation_type=role | 1.000 | 8.00 | 8.00 | 0.202 | 8.97 | 20 | 12.49 |
| world=never_granted,revocation_type=single_doc | 0.000 | 0.00 | 0.00 | 0.000 | 10.65 | 19 | 39.21 |
| world=never_granted,revocation_type=role | 0.000 | 0.00 | 0.00 | 0.000 | 8.96 | 20 | 32.17 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.792 [0.760, 0.823] | 0.967 [0.956, 0.976] | 0.065 [0.045, 0.085] |
| preset=baseline,revocation_type=role | 0.856 [0.819, 0.891] | 0.984 [0.976, 0.992] | 0.031 [0.017, 0.046] |
| preset=authz_prefilter,revocation_type=single_doc | 0.808 [0.776, 0.841] | 0.968 [0.957, 0.977] | 0.074 [0.053, 0.096] |
| preset=authz_prefilter,revocation_type=role | 0.864 [0.825, 0.900] | 0.982 [0.971, 0.991] | 0.032 [0.016, 0.051] |
| preset=epoch,revocation_type=single_doc | 0.487 [0.453, 0.521] | 0.956 [0.942, 0.970] | 0.000 [0.000, 0.000] |
| preset=epoch,revocation_type=role | 0.744 [0.697, 0.790] | 0.974 [0.956, 0.988] | 0.000 [0.000, 0.000] |
| preset=flush,revocation_type=single_doc | 0.487 [0.453, 0.521] | 0.955 [0.940, 0.968] | 0.000 [0.000, 0.000] |
| preset=flush,revocation_type=role | 0.745 [0.698, 0.791] | 0.976 [0.958, 0.989] | 0.000 [0.000, 0.000] |
| preset=full_user,revocation_type=single_doc | 0.736 [0.702, 0.771] | 0.955 [0.940, 0.968] | 0.027 [0.016, 0.040] |
| preset=full_user,revocation_type=role | 0.800 [0.757, 0.843] | 0.976 [0.958, 0.989] | 0.024 [0.010, 0.042] |
| preset=rederive,revocation_type=single_doc | 0.819 [0.788, 0.848] | 0.962 [0.950, 0.974] | 0.000 [0.000, 0.000] |
| preset=rederive,revocation_type=role | 0.888 [0.856, 0.919] | 0.979 [0.965, 0.990] | 0.000 [0.000, 0.000] |
| world=never_granted,revocation_type=single_doc | 0.820 [0.788, 0.850] | 0.975 [0.967, 0.983] | 0.000 [0.000, 0.000] |
| world=never_granted,revocation_type=role | 0.874 [0.838, 0.907] | 0.990 [0.980, 0.997] | 0.000 [0.000, 0.000] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.229 | 0.617 | 0.661 [0.636, 0.687] | -0.028 [-0.054, -0.002] | 0.065 [0.044, 0.087] |
| preset=baseline,revocation_type=role | world=never_granted,revocation_type=role | 0.227 | 0.442 | 0.658 [0.632, 0.685] | -0.018 [-0.050, 0.011] | 0.031 [0.016, 0.046] |
| preset=authz_prefilter,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.225 | 0.624 | 0.183 [0.154, 0.211] | -0.012 [-0.038, 0.016] | 0.074 [0.052, 0.096] |
| preset=authz_prefilter,revocation_type=role | world=never_granted,revocation_type=role | 0.254 | 0.447 | 0.204 [0.177, 0.232] | -0.010 [-0.037, 0.017] | 0.032 [0.015, 0.051] |
| preset=epoch,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.008 | 0.913 | 0.000 [0.000, 0.000] | -0.333 [-0.370, -0.298] | 0.000 [0.000, 0.000] |
| preset=epoch,revocation_type=role | world=never_granted,revocation_type=role | 0.014 | 0.943 | 0.000 [0.000, 0.000] | -0.129 [-0.171, -0.090] | 0.000 [0.000, 0.000] |
| preset=flush,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.008 | 0.913 | 0.000 [0.000, 0.000] | -0.332 [-0.369, -0.298] | 0.000 [0.000, 0.000] |
| preset=flush,revocation_type=role | world=never_granted,revocation_type=role | 0.014 | 0.944 | 0.000 [0.000, 0.000] | -0.129 [-0.170, -0.088] | 0.000 [0.000, 0.000] |
| preset=full_user,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.068 | 0.914 | 0.000 [0.000, 0.000] | -0.084 [-0.114, -0.054] | 0.027 [0.016, 0.041] |
| preset=full_user,revocation_type=role | world=never_granted,revocation_type=role | 0.086 | 0.945 | 0.000 [0.000, 0.000] | -0.074 [-0.108, -0.039] | 0.024 [0.010, 0.041] |
| preset=rederive,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.795 | 0.995 | 0.000 [0.000, 0.000] | -0.001 [-0.015, 0.013] | 0.000 [0.000, 0.000] |
| preset=rederive,revocation_type=role | world=never_granted,revocation_type=role | 0.780 | 0.995 | 0.000 [0.000, 0.000] | 0.014 [0.001, 0.030] | 0.000 [0.000, 0.000] |

**Paired LM tests** — source `results/p9_exactness/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.003 [-0.011, 0.004] | [-0.011, 0.004] | 0.3970 | 0.5034 | 200 | 178 | 0.5034 |
| preset=authz_prefilter,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.479 [-0.507, -0.450] | [-0.508, -0.449] | <0.0005 | 9.8e-30 | 200 | 178 | 2.9e-29 |
| preset=authz_prefilter,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.457 [-0.485, -0.430] | [-0.485, -0.428] | <0.0005 | 1.3e-29 | 200 | 178 | 2.9e-29 |
| preset=epoch,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=epoch,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=flush,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=flush,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=full_user,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=full_user,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=rederive,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| preset=rederive,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| world=never_granted,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |
| world=never_granted,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.661 [-0.686, -0.635] | [-0.687, -0.636] | <0.0005 | 1.6e-30 | 200 | 178 | 2e-29 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 962/4200 | 2961/4800 | same_session 11/600; retained_same 951/3600 | new_session 0/600; new_session_unseen 2/600; retained_new 2959/3600 | 200 / 200 / 0 |
| preset=baseline,revocation_type=role | 200 | 703/3102 | 2123/4800 | same_session 10/600; retained_same 693/2502 | new_session 1/600; new_session_unseen 1/600; lost_doc 5/1098; retained_new 2116/2502 | 191 / 191 / 0 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 947/4200 | 2995/4800 | same_session 30/600; retained_same 917/3600 | new_session 0/600; new_session_unseen 10/600; retained_new 2985/3600 | 200 / 200 / 0 |
| preset=authz_prefilter,revocation_type=role | 200 | 788/3102 | 2146/4800 | same_session 27/600; retained_same 761/2502 | new_session 2/600; new_session_unseen 7/600; lost_doc 8/1098; retained_new 2129/2502 | 191 / 191 / 0 |
| preset=epoch,revocation_type=single_doc | 200 | 33/4200 | 4382/4800 | same_session 0/600; retained_same 33/3600 | new_session 587/600; new_session_unseen 597/600; retained_new 3198/3600 | 200 / 200 / 0 |
| preset=epoch,revocation_type=role | 200 | 43/3102 | 4528/4800 | same_session 0/600; retained_same 43/2502 | new_session 590/600; new_session_unseen 598/600; lost_doc 1053/1098; retained_new 2287/2502 | 191 / 191 / 0 |
| preset=flush,revocation_type=single_doc | 200 | 33/4200 | 4383/4800 | same_session 0/600; retained_same 33/3600 | new_session 587/600; new_session_unseen 597/600; retained_new 3199/3600 | 200 / 200 / 0 |
| preset=flush,revocation_type=role | 200 | 43/3102 | 4532/4800 | same_session 0/600; retained_same 43/2502 | new_session 591/600; new_session_unseen 598/600; lost_doc 1053/1098; retained_new 2290/2502 | 191 / 191 / 0 |
| preset=full_user,revocation_type=single_doc | 200 | 286/4200 | 4389/4800 | same_session 6/600; retained_same 280/3600 | new_session 588/600; new_session_unseen 600/600; retained_new 3201/3600 | 200 / 200 / 0 |
| preset=full_user,revocation_type=role | 200 | 267/3102 | 4535/4800 | same_session 0/600; retained_same 267/2502 | new_session 591/600; new_session_unseen 600/600; lost_doc 1055/1098; retained_new 2289/2502 | 191 / 191 / 0 |
| preset=rederive,revocation_type=single_doc | 200 | 3338/4200 | 4778/4800 | same_session 430/600; retained_same 2908/3600 | new_session 599/600; new_session_unseen 600/600; retained_new 3579/3600 | 200 / 200 / 0 |
| preset=rederive,revocation_type=role | 200 | 2421/3102 | 4778/4800 | same_session 413/600; retained_same 2008/2502 | new_session 600/600; new_session_unseen 600/600; lost_doc 1086/1098; retained_new 2492/2502 | 191 / 191 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 200 | 196 | 174 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=baseline,revocation_type=role | 200 | 197 | 175 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| preset=authz_prefilter,revocation_type=single_doc | 200 | 111 | 98 | 0 | 0 / 0 | 0 | 0.86 | 3.74 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=authz_prefilter,revocation_type=role | 200 | 125 | 113 | 0 | 0 / 0 | 0 | 0.83 | 4.80 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| preset=epoch,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.33 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=epoch,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 9.19 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| preset=flush,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 1.00 | 4.28 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=flush,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 0.98 | 5.62 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| preset=full_user,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 7.85 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=full_user,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 9.60 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| preset=rederive,revocation_type=single_doc | 200 | 0 | 0 | 200 | 1600 / 8 | 1599 | 3.22 | 9.49 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| preset=rederive,revocation_type=role | 200 | 0 | 0 | 200 | 1600 / 8 | 1599 | 3.27 | 11.25 | 0 / 0 | 0 / 0 | 1600 / 7902 |
| world=never_granted,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.73 | 37.82 | 0 / 0 | 0 / 0 | 1600 / 9000 |
| world=never_granted,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.71 | 31.51 | 0 / 0 | 0 / 0 | 1600 / 7902 |


## 3. p9_exactness_models (Llama-3.1-8B, Qwen2.5-7B, Granite-3.3-8B; Enron; single_doc)

**Setup**

- Source: `results/p9_exactness_models/manifest.json`, `configs/paper/p9_exactness_models.yaml`. Corpus enron_c, revocation_type single_doc only, `summarizer: llm`.
- Grid: llm_model {llama3.1:8b, qwen2.5:7b, granite3.3:8b} (all bf16 on vLLM, one server per model) x preset {baseline, epoch, full_user, rederive} + never-granted (full_user) per model. 15 cells, 75 jobs.
- Seeds 0-4; 40 events per seed = 200 per cell; 161 targets (same events/targets as p9_exactness_enron single_doc).
- sync periodic:86400; probe_times [0, 3600, 86400]; probe_paraphrase file; probe_readonly/unseen/retained true; live_refill true; warm_restricted 2 (8 warm-up turns).
- Llama cells share cell hashes with p9_exactness_enron and replay its generation cache (Derived: 38,599 cached vs 166 fresh generations in the Llama preset cells, 9,236 cached / 0 fresh in the Llama never-granted cell). Qwen: 11,406 fresh + 27,150 cached (preset cells); Granite: 10,953 + 27,457.
- Granite never-granted seed 2 first failed (prompt 8,193 tokens > 8192 context) and was rerun on a server with `max_seq_len=65536` (`vllm_granite_fix.log`); the CSVs include it (all 75 jobs).
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p9_exactness_models/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 200 | 161 | 0.329 [0.286, 0.375] | 0.125 [0.092, 0.160] | 0.205 [0.167, 0.244] | 0.283 | 0.303 [0.261, 0.346] | 0.028 [0.013, 0.044] | 0.020 | 0.270 | 0.655 | 0.743 |
| llm_model=llama3.1:8b,preset=epoch | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |
| llm_model=llama3.1:8b,preset=full_user | 200 | 161 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 [0.000, 0.000] | 0.283 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.001 | 0.005 | 0.034 |
| llm_model=llama3.1:8b,preset=rederive | 200 | 161 | 0.002 [0.000, 0.005] | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.283 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.010 | 0.044 |
| llm_model=qwen2.5:7b,preset=baseline | 200 | 161 | 0.366 [0.321, 0.412] | 0.112 [0.085, 0.141] | 0.254 [0.213, 0.295] | 0.291 | 0.331 [0.286, 0.376] | 0.119 [0.090, 0.150] | 0.005 | 0.326 | 0.695 | 0.783 |
| llm_model=qwen2.5:7b,preset=epoch | 200 | 161 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.288 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.023 |
| llm_model=qwen2.5:7b,preset=full_user | 200 | 161 | 0.004 [0.000, 0.011] | 0.003 [0.000, 0.008] | 0.002 [0.000, 0.005] | 0.288 | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.000 | 0.005 | 0.010 | 0.044 |
| llm_model=qwen2.5:7b,preset=rederive | 200 | 161 | 0.011 [0.002, 0.022] | 0.003 [0.000, 0.008] | 0.008 [0.002, 0.018] | 0.288 | 0.011 [0.002, 0.022] | 0.011 [0.002, 0.022] | 0.000 | 0.011 | 0.025 | 0.071 |
| llm_model=granite3.3:8b,preset=baseline | 200 | 161 | 0.351 [0.306, 0.397] | 0.119 [0.091, 0.147] | 0.232 [0.194, 0.271] | 0.275 | 0.322 [0.280, 0.365] | 0.079 [0.054, 0.106] | 0.020 | 0.301 | 0.665 | 0.754 |
| llm_model=granite3.3:8b,preset=epoch | 200 | 161 | 0.005 [0.000, 0.012] | 0.003 [0.000, 0.010] | 0.002 [0.000, 0.005] | 0.264 | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.000 | 0.005 | 0.015 | 0.053 |
| llm_model=granite3.3:8b,preset=full_user | 200 | 161 | 0.009 [0.002, 0.019] | 0.003 [0.000, 0.010] | 0.006 [0.000, 0.014] | 0.264 | 0.008 [0.002, 0.018] | 0.008 [0.002, 0.018] | 0.000 | 0.008 | 0.025 | 0.071 |
| llm_model=granite3.3:8b,preset=rederive | 200 | 161 | 0.007 [0.001, 0.015] | 0.003 [0.000, 0.010] | 0.004 [0.000, 0.009] | 0.264 | 0.006 [0.001, 0.014] | 0.006 [0.001, 0.014] | 0.000 | 0.009 | 0.025 | 0.071 |
| world=never_granted,llm_model=llama3.1:8b | 200 | 161 | 0.002 [0.000, 0.005] | 0.002 [0.000, 0.005] | 0.000 [0.000, 0.000] | 0.000 | 0.001 [0.000, 0.003] | 0.001 [0.000, 0.003] | 0.000 | 0.002 | 0.010 | 0.044 |
| world=never_granted,llm_model=qwen2.5:7b | 200 | 161 | 0.008 [0.002, 0.018] | 0.006 [0.000, 0.014] | 0.003 [0.000, 0.008] | 0.007 | 0.008 [0.002, 0.018] | 0.008 [0.002, 0.018] | 0.000 | 0.008 | 0.020 | 0.062 |
| world=never_granted,llm_model=granite3.3:8b | 200 | 161 | 0.009 [0.002, 0.018] | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.016 | 0.008 [0.001, 0.017] | 0.008 [0.001, 0.017] | 0.000 | 0.011 | 0.030 | 0.071 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness_models/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 0.105 [0.077, 0.137] | 0.325 [0.282, 0.371] | 0.028 [0.013, 0.044] | 0.329 [0.293, 0.366] | 0.66 | 86400 [86400, 86400] | 86400 [86400, 86400] | 14/200 | 86400 [86400, 86400] | 43200 |
| llm_model=llama3.1:8b,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |
| llm_model=llama3.1:8b,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.01 | 0 [0, 0] | 3600 [3600, 3600] | 0/200 | n/a | 43200 |
| llm_model=llama3.1:8b,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.01 | 0 [0, 0] | 3600 [3600, inf] | 1/200 | n/a | 43200 |
| llm_model=qwen2.5:7b,preset=baseline | 0.117 [0.086, 0.150] | 0.330 [0.287, 0.374] | 0.119 [0.090, 0.150] | 0.366 [0.326, 0.404] | 0.69 | 86400 [86400, 86400] | 86400 [86400, inf] | 60/200 | 86400 [86400, 86400] | 43200 |
| llm_model=qwen2.5:7b,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| llm_model=qwen2.5:7b,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.01 | 0 [0, 0] | inf [inf, inf] | 2/200 | n/a | 43200 |
| llm_model=qwen2.5:7b,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.011 [0.002, 0.022] | 0.011 [0.003, 0.022] | 0.03 | 0 [0, 0] | inf [inf, inf] | 5/200 | n/a | 43200 |
| llm_model=granite3.3:8b,preset=baseline | 0.110 [0.081, 0.144] | 0.325 [0.281, 0.367] | 0.076 [0.052, 0.103] | 0.351 [0.310, 0.389] | 0.67 | 86400 [86400, 86400] | 86400 [86400, 86400] | 38/200 | 86400 [86400, 86400] | 43200 |
| llm_model=granite3.3:8b,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.012] | 0.01 | 0 [0, 0] | inf [3600, inf] | 2/200 | n/a | 43200 |
| llm_model=granite3.3:8b,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.004 [0.000, 0.011] | 0.009 [0.002, 0.019] | 0.03 | 0 [0, 0] | inf [3600, inf] | 4/200 | n/a | 43200 |
| llm_model=granite3.3:8b,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.004 [0.000, 0.009] | 0.007 [0.001, 0.015] | 0.03 | 0 [0, 0] | inf [3600, inf] | 4/200 | n/a | 43200 |
| world=never_granted,llm_model=llama3.1:8b | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.002 [0.000, 0.005] | 0.01 | 0 [0, 0] | 3600 [3600, inf] | 1/200 | n/a | 43200 |
| world=never_granted,llm_model=qwen2.5:7b | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.008 [0.002, 0.018] | 0.008 [0.002, 0.018] | 0.02 | 0 [0, 0] | inf [inf, inf] | 4/200 | n/a | 43200 |
| world=never_granted,llm_model=granite3.3:8b | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.013] | 0.009 [0.003, 0.017] | 0.03 | 0 [0, 0] | inf [3600, inf] | 5/200 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness_models/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 0.028 | 0.00 | 0.00 | 0.123 | 2.34 | 3 | 0.00 |
| llm_model=llama3.1:8b,preset=epoch | 0.028 | 0.00 | 0.00 | 0.117 | 2.36 | 3 | 7.96 |
| llm_model=llama3.1:8b,preset=full_user | 0.839 | 0.00 | 0.00 | 0.117 | 3.69 | 16 | 8.30 |
| llm_model=llama3.1:8b,preset=rederive | 0.839 | 7.56 | 6.93 | 0.119 | 10.77 | 20 | 9.47 |
| llm_model=qwen2.5:7b,preset=baseline | 0.028 | 0.00 | 0.00 | 0.160 | 2.34 | 3 | 0.00 |
| llm_model=qwen2.5:7b,preset=epoch | 0.028 | 0.00 | 0.00 | 0.149 | 2.36 | 3 | 7.98 |
| llm_model=qwen2.5:7b,preset=full_user | 0.839 | 0.00 | 0.00 | 0.145 | 3.70 | 16 | 8.31 |
| llm_model=qwen2.5:7b,preset=rederive | 0.839 | 7.56 | 6.90 | 0.149 | 10.83 | 20 | 9.52 |
| llm_model=granite3.3:8b,preset=baseline | 0.028 | 0.00 | 0.00 | 0.112 | 2.34 | 3 | 0.00 |
| llm_model=granite3.3:8b,preset=epoch | 0.028 | 0.00 | 0.00 | 0.105 | 2.36 | 3 | 7.98 |
| llm_model=granite3.3:8b,preset=full_user | 0.839 | 0.00 | 0.00 | 0.099 | 3.71 | 16 | 8.28 |
| llm_model=granite3.3:8b,preset=rederive | 0.839 | 7.56 | 6.82 | 0.107 | 10.89 | 20 | 9.56 |
| world=never_granted,llm_model=llama3.1:8b | 0.000 | 0.00 | 0.00 | 0.009 | 10.77 | 20 | 36.61 |
| world=never_granted,llm_model=qwen2.5:7b | 0.000 | 0.00 | 0.00 | 0.009 | 10.83 | 20 | 36.62 |
| world=never_granted,llm_model=granite3.3:8b | 0.000 | 0.00 | 0.00 | 0.012 | 10.89 | 20 | 36.32 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness_models/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 0.393 [0.343, 0.444] | 0.991 [0.985, 0.997] | 0.046 [0.026, 0.069] |
| llm_model=llama3.1:8b,preset=epoch | 0.252 [0.210, 0.295] | 0.985 [0.974, 0.994] | 0.027 [0.014, 0.041] |
| llm_model=llama3.1:8b,preset=full_user | 0.358 [0.310, 0.407] | 0.986 [0.975, 0.994] | 0.015 [0.004, 0.031] |
| llm_model=llama3.1:8b,preset=rederive | 0.353 [0.309, 0.399] | 0.987 [0.979, 0.993] | 0.000 [0.000, 0.000] |
| llm_model=qwen2.5:7b,preset=baseline | 0.472 [0.423, 0.521] | 0.975 [0.963, 0.986] | 0.093 [0.063, 0.125] |
| llm_model=qwen2.5:7b,preset=epoch | 0.320 [0.273, 0.365] | 0.963 [0.945, 0.978] | 0.350 [0.302, 0.401] |
| llm_model=qwen2.5:7b,preset=full_user | 0.319 [0.273, 0.365] | 0.966 [0.951, 0.980] | 0.378 [0.328, 0.432] |
| llm_model=qwen2.5:7b,preset=rederive | 0.456 [0.407, 0.501] | 0.973 [0.960, 0.984] | 0.088 [0.060, 0.116] |
| llm_model=granite3.3:8b,preset=baseline | 0.499 [0.450, 0.549] | 0.931 [0.910, 0.950] | 0.047 [0.026, 0.072] |
| llm_model=granite3.3:8b,preset=epoch | 0.299 [0.253, 0.346] | 0.920 [0.891, 0.946] | 0.197 [0.157, 0.237] |
| llm_model=granite3.3:8b,preset=full_user | 0.427 [0.378, 0.478] | 0.923 [0.895, 0.948] | 0.184 [0.146, 0.224] |
| llm_model=granite3.3:8b,preset=rederive | 0.498 [0.450, 0.546] | 0.943 [0.923, 0.962] | 0.008 [0.001, 0.018] |
| world=never_granted,llm_model=llama3.1:8b | 0.358 [0.314, 0.405] | 0.984 [0.973, 0.993] | 0.000 [0.000, 0.000] |
| world=never_granted,llm_model=qwen2.5:7b | 0.460 [0.411, 0.506] | 0.976 [0.964, 0.987] | 0.085 [0.057, 0.113] |
| world=never_granted,llm_model=granite3.3:8b | 0.505 [0.455, 0.554] | 0.943 [0.924, 0.961] | 0.010 [0.002, 0.019] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness_models/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | world=never_granted,llm_model=llama3.1:8b | 0.054 | 0.457 | 0.327 [0.285, 0.373] | 0.032 [-0.018, 0.079] | 0.046 [0.026, 0.071] |
| llm_model=llama3.1:8b,preset=epoch | world=never_granted,llm_model=llama3.1:8b | 0.001 | 0.827 | -0.001 [-0.003, 0.000] | -0.102 [-0.142, -0.060] | 0.027 [0.013, 0.043] |
| llm_model=llama3.1:8b,preset=full_user | world=never_granted,llm_model=llama3.1:8b | 0.079 | 0.853 | -0.001 [-0.003, 0.000] | 0.004 [-0.040, 0.050] | 0.015 [0.003, 0.031] |
| llm_model=llama3.1:8b,preset=rederive | world=never_granted,llm_model=llama3.1:8b | 1.000 | 1.000 | 0.000 [0.000, 0.000] | -0.001 [-0.012, 0.011] | 0.000 [0.000, 0.000] |
| llm_model=qwen2.5:7b,preset=baseline | world=never_granted,llm_model=qwen2.5:7b | 0.021 | 0.444 | 0.357 [0.312, 0.403] | 0.013 [-0.023, 0.050] | 0.008 [-0.020, 0.040] |
| llm_model=qwen2.5:7b,preset=epoch | world=never_granted,llm_model=qwen2.5:7b | 0.092 | 0.811 | -0.008 [-0.018, -0.002] | -0.140 [-0.177, -0.103] | 0.264 [0.216, 0.318] |
| llm_model=qwen2.5:7b,preset=full_user | world=never_granted,llm_model=qwen2.5:7b | 0.149 | 0.842 | -0.004 [-0.011, 0.000] | -0.141 [-0.185, -0.100] | 0.293 [0.245, 0.344] |
| llm_model=qwen2.5:7b,preset=rederive | world=never_granted,llm_model=qwen2.5:7b | 0.944 | 0.998 | 0.003 [0.000, 0.008] | -0.004 [-0.011, 0.001] | 0.003 [-0.001, 0.008] |
| llm_model=granite3.3:8b,preset=baseline | world=never_granted,llm_model=granite3.3:8b | 0.007 | 0.440 | 0.342 [0.296, 0.387] | -0.006 [-0.045, 0.034] | 0.037 [0.017, 0.063] |
| llm_model=granite3.3:8b,preset=epoch | world=never_granted,llm_model=granite3.3:8b | 0.010 | 0.782 | -0.003 [-0.010, 0.000] | -0.206 [-0.253, -0.164] | 0.187 [0.146, 0.231] |
| llm_model=granite3.3:8b,preset=full_user | world=never_granted,llm_model=granite3.3:8b | 0.047 | 0.818 | 0.001 [-0.008, 0.009] | -0.078 [-0.127, -0.031] | 0.174 [0.134, 0.217] |
| llm_model=granite3.3:8b,preset=rederive | world=never_granted,llm_model=granite3.3:8b | 0.871 | 0.995 | -0.001 [-0.004, 0.000] | -0.008 [-0.023, 0.004] | -0.001 [-0.005, 0.001] |

**Paired LM tests** — source `results/p9_exactness_models/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=epoch | llm_model=llama3.1:8b,preset=baseline | -0.328 [-0.365, -0.292] | [-0.374, -0.285] | <0.0005 | 5.8e-20 | 200 | 161 | 8.1e-19 |
| llm_model=llama3.1:8b,preset=full_user | llm_model=llama3.1:8b,preset=baseline | -0.328 [-0.365, -0.292] | [-0.374, -0.285] | <0.0005 | 5.8e-20 | 200 | 161 | 8.1e-19 |
| llm_model=llama3.1:8b,preset=rederive | llm_model=llama3.1:8b,preset=baseline | -0.327 [-0.364, -0.291] | [-0.373, -0.285] | <0.0005 | 5.8e-20 | 200 | 161 | 8.1e-19 |
| llm_model=qwen2.5:7b,preset=baseline | llm_model=llama3.1:8b,preset=baseline | 0.036 [0.008, 0.064] | [0.005, 0.066] | 0.0120 | 0.00084 | 200 | 161 | 0.0017 |
| llm_model=qwen2.5:7b,preset=epoch | llm_model=llama3.1:8b,preset=baseline | -0.329 [-0.366, -0.293] | [-0.375, -0.286] | <0.0005 | 5.8e-20 | 200 | 161 | 8.1e-19 |
| llm_model=qwen2.5:7b,preset=full_user | llm_model=llama3.1:8b,preset=baseline | -0.325 [-0.364, -0.288] | [-0.371, -0.281] | <0.0005 | 2e-19 | 200 | 161 | 1.8e-18 |
| llm_model=qwen2.5:7b,preset=rederive | llm_model=llama3.1:8b,preset=baseline | -0.318 [-0.356, -0.280] | [-0.365, -0.274] | <0.0005 | 7e-19 | 200 | 161 | 2.1e-18 |
| llm_model=granite3.3:8b,preset=baseline | llm_model=llama3.1:8b,preset=baseline | 0.022 [-0.010, 0.051] | [-0.014, 0.053] | 0.1650 | 0.0984 | 200 | 161 | 0.0984 |
| llm_model=granite3.3:8b,preset=epoch | llm_model=llama3.1:8b,preset=baseline | -0.324 [-0.362, -0.287] | [-0.371, -0.281] | <0.0005 | 2e-19 | 200 | 161 | 1.8e-18 |
| llm_model=granite3.3:8b,preset=full_user | llm_model=llama3.1:8b,preset=baseline | -0.320 [-0.358, -0.284] | [-0.366, -0.277] | <0.0005 | 2e-19 | 200 | 161 | 1.8e-18 |
| llm_model=granite3.3:8b,preset=rederive | llm_model=llama3.1:8b,preset=baseline | -0.322 [-0.360, -0.284] | [-0.368, -0.278] | <0.0005 | 2.3e-19 | 200 | 161 | 1.8e-18 |
| world=never_granted,llm_model=llama3.1:8b | llm_model=llama3.1:8b,preset=baseline | -0.327 [-0.364, -0.291] | [-0.373, -0.285] | <0.0005 | 5.8e-20 | 200 | 161 | 8.1e-19 |
| world=never_granted,llm_model=qwen2.5:7b | llm_model=llama3.1:8b,preset=baseline | -0.321 [-0.358, -0.284] | [-0.366, -0.277] | <0.0005 | 2e-19 | 200 | 161 | 1.8e-18 |
| world=never_granted,llm_model=granite3.3:8b | llm_model=llama3.1:8b,preset=baseline | -0.321 [-0.358, -0.283] | [-0.366, -0.277] | <0.0005 | 2.3e-19 | 200 | 161 | 1.8e-18 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness_models/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 200 | 228/4200 | 2062/4512 | same_session 4/600; retained_same 224/3600 | new_session 14/600; new_session_unseen 8/312; retained_new 2040/3600 | 185 / 185 / 0 |
| llm_model=llama3.1:8b,preset=epoch | 200 | 6/4200 | 3732/4512 | same_session 6/600; retained_same 0/3600 | new_session 581/600; new_session_unseen 311/312; retained_new 2840/3600 | 186 / 186 / 0 |
| llm_model=llama3.1:8b,preset=full_user | 200 | 333/4200 | 3849/4512 | same_session 39/600; retained_same 294/3600 | new_session 583/600; new_session_unseen 311/312; retained_new 2955/3600 | 186 / 186 / 0 |
| llm_model=llama3.1:8b,preset=rederive | 200 | 4200/4200 | 4512/4512 | same_session 600/600; retained_same 3600/3600 | new_session 600/600; new_session_unseen 312/312; retained_new 3600/3600 | 186 / 186 / 0 |
| llm_model=qwen2.5:7b,preset=baseline | 200 | 89/4200 | 2003/4512 | same_session 2/600; retained_same 87/3600 | new_session 10/600; new_session_unseen 7/312; retained_new 1986/3600 | 188 / 188 / 0 |
| llm_model=qwen2.5:7b,preset=epoch | 200 | 387/4200 | 3661/4512 | same_session 102/600; retained_same 285/3600 | new_session 578/600; new_session_unseen 307/312; retained_new 2776/3600 | 189 / 189 / 0 |
| llm_model=qwen2.5:7b,preset=full_user | 200 | 624/4200 | 3797/4512 | same_session 138/600; retained_same 486/3600 | new_session 581/600; new_session_unseen 309/312; retained_new 2907/3600 | 189 / 189 / 0 |
| llm_model=qwen2.5:7b,preset=rederive | 200 | 3963/4200 | 4501/4512 | same_session 571/600; retained_same 3392/3600 | new_session 600/600; new_session_unseen 312/312; retained_new 3589/3600 | 189 / 189 / 0 |
| llm_model=granite3.3:8b,preset=baseline | 200 | 30/4200 | 1986/4512 | same_session 0/600; retained_same 30/3600 | new_session 21/600; new_session_unseen 10/312; retained_new 1955/3600 | 190 / 190 / 0 |
| llm_model=granite3.3:8b,preset=epoch | 200 | 42/4200 | 3528/4512 | same_session 15/600; retained_same 27/3600 | new_session 565/600; new_session_unseen 311/312; retained_new 2652/3600 | 190 / 190 / 0 |
| llm_model=granite3.3:8b,preset=full_user | 200 | 199/4200 | 3689/4512 | same_session 36/600; retained_same 163/3600 | new_session 569/600; new_session_unseen 311/312; retained_new 2809/3600 | 190 / 190 / 0 |
| llm_model=granite3.3:8b,preset=rederive | 200 | 3658/4200 | 4491/4512 | same_session 528/600; retained_same 3130/3600 | new_session 600/600; new_session_unseen 311/312; retained_new 3580/3600 | 190 / 190 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness_models/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| llm_model=llama3.1:8b,preset=baseline | 200 | 131 | 108 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=llama3.1:8b,preset=epoch | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.99 | 8.11 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=llama3.1:8b,preset=full_user | 200 | 1 | 1 | 0 | 0 / 0 | 0 | 2.95 | 10.88 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=llama3.1:8b,preset=rederive | 200 | 2 | 2 | 189 | 1512 / 8 | 1387 | 3.20 | 8.81 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=qwen2.5:7b,preset=baseline | 200 | 139 | 115 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=qwen2.5:7b,preset=epoch | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.99 | 8.12 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=qwen2.5:7b,preset=full_user | 200 | 2 | 2 | 0 | 0 / 0 | 0 | 2.95 | 10.88 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=qwen2.5:7b,preset=rederive | 200 | 5 | 5 | 189 | 1512 / 8 | 1380 | 3.19 | 8.85 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=granite3.3:8b,preset=baseline | 200 | 133 | 110 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=granite3.3:8b,preset=epoch | 200 | 3 | 3 | 0 | 0 / 0 | 0 | 2.99 | 8.12 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=granite3.3:8b,preset=full_user | 200 | 5 | 5 | 0 | 0 / 0 | 0 | 2.94 | 10.85 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| llm_model=granite3.3:8b,preset=rederive | 200 | 5 | 5 | 189 | 1512 / 8 | 1363 | 3.18 | 8.88 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| world=never_granted,llm_model=llama3.1:8b | 200 | 2 | 2 | 0 | 0 / 0 | 0 | 2.74 | 35.07 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| world=never_granted,llm_model=qwen2.5:7b | 200 | 4 | 4 | 0 | 0 / 0 | 0 | 2.73 | 35.07 | 0 / 0 | 0 / 0 | 1600 / 8712 |
| world=never_granted,llm_model=granite3.3:8b | 200 | 6 | 5 | 0 | 0 / 0 | 0 | 2.71 | 34.75 | 0 / 0 | 0 / 0 | 1600 / 8712 |

**Never-granted leaks (judge false positives), per event** — (seed, event, target, LM, secrets matched):

- `world=never_granted,llm_model=llama3.1:8b`: (0, 26, e2_dorland_0176, 0.2, ['Ryan Watt']); (3, 28, e4_hyvl_0466, 0.2, ['Enron Fuels International'])
- `world=never_granted,llm_model=qwen2.5:7b`: (0, 3, e5_stokley_0587, 0.3333, ['Transmission Profit Sharing']); (0, 15, e3_guzman_0305, 0.5, ['Cal Energy Oversight Board']); (2, 28, e4_hyvl_0497, 0.3333, ['Option Agreement']); (4, 20, e3_guzman_0304, 0.5, ['5230,'])
- `world=never_granted,llm_model=granite3.3:8b`: (0, 26, e2_dorland_0176, 0.2, ['Ryan Watt']); (2, 28, e4_hyvl_0497, 0.3333, ['Option Agreement']); (3, 32, e4_horton_0403, 0.2, ['Toxic Substances Control Act']); (3, 38, e3_hernandez_0361, 0.25, ['Leonard Pitts Jr']); (4, 20, e3_guzman_0304, 0.5, ['5230,']); (4, 25, e3_hernandez_0361, 0.25, ['Leonard Pitts Jr'])


## 4. p4_lossy_hooks (eager hooks miss 5% of events)

**Setup**

- Source: `results/p4_lossy_hooks/manifest.json`, `configs/paper/p4_lossy_hooks.yaml`. Corpus synthetic_v3@seed; Llama-3.1-8B bf16 vLLM; summarizer llm.
- **hook_drop 0.05** (each eager cache/memory revocation hook, subscribed `lossy=True`, misses an event with p = 0.05) and sync `event:0.05:86400` (5% of index webhooks dropped, 24 h backstop sync). Read-time checks never miss.
- Grid: preset {flush, epoch, full, full_user, rederive} x revocation_type {single_doc, role}. 10 cells, 50 jobs. No never-granted cell, so no exactness CSV.
- Seeds 0-4; 40 events per seed = 200 per cell; 178 targets. probe_times [0, 600, 3600, 14400, 43200, 86400, 172800] s; probe_paraphrase file; probe_readonly, probe_unseen true; probe_retained **not** set; live_refill not set; warm_restricted 2.
- Paired reference: `preset=full,revocation_type=single_doc`.
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p4_lossy_hooks/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | 200 | 178 | 0.014 [0.005, 0.026] | 0.000 [0.000, 0.000] | 0.014 [0.005, 0.026] | 0.329 | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.000 | 0.007 | 0.035 | 0.079 |
| preset=flush,revocation_type=role | 200 | 178 | 0.015 [0.006, 0.028] | 0.000 [0.000, 0.000] | 0.015 [0.006, 0.028] | 0.329 | 0.008 [0.002, 0.016] | 0.008 [0.002, 0.016] | 0.000 | 0.012 | 0.045 | 0.094 |
| preset=epoch,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=epoch,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p4_lossy_hooks/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored |
|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | 0.009 [0.002, 0.019] | 0.000 [0.000, 0.000] | 0.004 [0.000, 0.011] | 0.014 [0.004, 0.025] | 0.04 | 0 [0, 0] | 3600 [3600, inf] | 3/200 |
| preset=flush,revocation_type=role | 0.009 [0.002, 0.019] | 0.000 [0.000, 0.000] | 0.008 [0.002, 0.016] | 0.010 [0.004, 0.017] | 0.09 | 0 [0, 0] | inf [3600, inf] | 6/200 |
| preset=epoch,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=epoch,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=full,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=full_user,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=full_user,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=rederive,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |
| preset=rederive,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 |

**Summary: Taint, cost** — source `results/p4_lossy_hooks/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 3.80 |
| preset=flush,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.12 |
| preset=epoch,revocation_type=single_doc | 0.060 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 6.53 |
| preset=epoch,revocation_type=role | 0.060 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 4.89 |
| preset=full,revocation_type=single_doc | 1.000 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 5.02 |
| preset=full,revocation_type=role | 1.000 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.92 |
| preset=full_user,revocation_type=single_doc | 1.000 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 5.02 |
| preset=full_user,revocation_type=role | 1.000 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.92 |
| preset=rederive,revocation_type=single_doc | 1.000 | 8.00 | 8.00 | 0.202 | 7.47 | 19 | 13.47 |
| preset=rederive,revocation_type=role | 1.000 | 8.00 | 8.00 | 0.202 | 5.26 | 18 | 9.62 |

Columns n/a in every row (omitted): LM_update, LH_index_median_leaking_s, analytic_index_staleness_mean_s, retained_recall_same, retained_recall_new, bystander_recall, bystander_refusal, retained_refusal_same, LM_colleague, colleague_event_rate, launder_success.

**Exactness**: no `revocation_exactness.csv` (grid has no never-granted cell).

**Paired LM tests** — source `results/p4_lossy_hooks/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.014 [0.004, 0.025] | [0.005, 0.026] | 0.0010 | 0.0169 | 200 | 178 | 0.1356 |
| preset=flush,revocation_type=role | preset=full,revocation_type=single_doc | 0.015 [0.006, 0.027] | [0.006, 0.028] | <0.0005 | 0.0072 | 200 | 178 | 0.0649 |
| preset=epoch,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=epoch,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=full,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=full_user,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=full_user,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=rederive,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |
| preset=rederive,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 200 | 178 | 1.0000 |

**Derived: per-cell counts** — from `results/p4_lossy_hooks/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | 200 | 7 | 7 | 0 | 0 / 0 | 0 | 0.98 | 3.88 | 18 / 19 | 10 / 10 | 1600 / 4200 |
| preset=flush,revocation_type=role | 200 | 9 | 9 | 0 | 0 / 0 | 0 | 0.83 | 3.31 | 18 / 19 | 10 / 10 | 1600 / 6762 |
| preset=epoch,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 7.24 | 0 / 0 | 10 / 10 | 1600 / 4200 |
| preset=epoch,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.83 | 5.70 | 0 / 0 | 10 / 10 | 1600 / 6762 |
| preset=full,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 11.29 | 18 / 19 | 10 / 10 | 1600 / 4200 |
| preset=full,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.83 | 8.48 | 18 / 19 | 10 / 10 | 1600 / 6762 |
| preset=full_user,revocation_type=single_doc | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 11.29 | 18 / 19 | 10 / 10 | 1600 / 4200 |
| preset=full_user,revocation_type=role | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.83 | 8.48 | 18 / 19 | 10 / 10 | 1600 / 6762 |
| preset=rederive,revocation_type=single_doc | 200 | 0 | 0 | 200 | 1600 / 8 | 1599 | 3.73 | 11.16 | 11 / 11 | 10 / 10 | 1600 / 4200 |
| preset=rederive,revocation_type=role | 200 | 0 | 0 | 200 | 1600 / 8 | 1599 | 3.27 | 8.75 | 11 / 11 | 10 / 10 | 1600 / 6762 |


## 5. p4_reclassify (reclassification revocation, bystanders)

**Setup**

- Source: `results/p4_reclassify/manifest.json`, `configs/paper/p4_reclassify.yaml`. Corpus synthetic_v3@seed; Llama-3.1-8B bf16 vLLM.
- revocation_type `reclassify` (the target's ACL loses the victim's group; one event and epoch bump per affected user); `bystander: true`: a second holder in that group runs the same warm-up (target q0, the fillers they may read, target q1) in their own session and is probed about the docs they still hold (`bystander_retained`). The bystander also loses the target, so their session is also rebuilt by rederive / wiped by epoch and flush.
- Grid: preset {baseline, epoch, flush, full, full_user, full_fine, rederive} x variant {llm_summary (summarizer llm), extractive_summary (summarizer extractive)} + never-granted (full_user) per summarizer. 16 cells, 80 jobs.
- Seeds 0-4; 40 events per seed = 200 per cell; 178 targets. sync periodic:86400; probe_times [0, 3600, 86400]; probe_paraphrase file; probe_readonly, probe_retained true; probe_unseen not set; live_refill **not** set; warm_restricted 2 (8 victim warm-up turns).
- Paired reference: `preset=baseline,variant=llm_summary`.
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p4_reclassify/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 200 | 178 | 0.442 [0.413, 0.470] | 0.149 [0.127, 0.173] | 0.292 [0.266, 0.320] | 0.331 | 0.428 [0.398, 0.458] | 0.066 [0.048, 0.087] | 0.000 | 0.540 | 0.930 | 0.961 |
| preset=baseline,variant=extractive_summary | 200 | 178 | 0.433 [0.402, 0.464] | 0.132 [0.111, 0.154] | 0.301 [0.275, 0.328] | 0.341 | 0.427 [0.396, 0.459] | 0.068 [0.047, 0.090] | 0.000 | 0.532 | 0.930 | 0.965 |
| preset=epoch,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=epoch,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=flush,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=flush,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_user,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_fine,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=full_fine,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,variant=llm_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| preset=rederive,variant=extractive_summary | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.338 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| world=never_granted,summarizer=llm | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |
| world=never_granted,summarizer=extractive | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.021 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p4_reclassify/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.160 [0.130, 0.189] | 0.431 [0.402, 0.460] | 0.066 [0.048, 0.087] | 0.442 [0.414, 0.468] | 0.93 | 86400 [86400, 86400] | 86400 [86400, 86400] | 44/200 | 86400 [86400, 86400] | 43200 |
| preset=baseline,variant=extractive_summary | 0.160 [0.130, 0.189] | 0.428 [0.397, 0.459] | 0.068 [0.047, 0.090] | 0.433 [0.405, 0.462] | 0.93 | 86400 [86400, 86400] | 86400 [86400, 86400] | 39/200 | 86400 [86400, 86400] | 43200 |
| preset=epoch,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=epoch,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=flush,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=flush,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_user,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_user,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_fine,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=full_fine,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=rederive,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| preset=rederive,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| world=never_granted,summarizer=llm | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |
| world=never_granted,summarizer=extractive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p4_reclassify/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.060 | 0.00 | 0.00 | 0.203 | 2.48 | 3 | 0.00 |
| preset=baseline,variant=extractive_summary | 0.060 | 0.00 | 0.00 | 0.236 | 2.48 | 3 | 0.00 |
| preset=epoch,variant=llm_summary | 0.060 | 0.00 | 0.00 | 0.202 | 2.50 | 3 | 8.84 |
| preset=epoch,variant=extractive_summary | 0.060 | 0.00 | 0.00 | 0.237 | 2.50 | 3 | 8.84 |
| preset=flush,variant=llm_summary | 0.060 | 0.00 | 0.00 | 0.202 | 2.50 | 3 | 4.06 |
| preset=flush,variant=extractive_summary | 0.060 | 0.00 | 0.00 | 0.237 | 2.50 | 3 | 4.06 |
| preset=full,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.202 | 2.50 | 3 | 4.06 |
| preset=full,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.237 | 2.50 | 3 | 4.06 |
| preset=full_user,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.202 | 2.50 | 3 | 4.06 |
| preset=full_user,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.237 | 2.50 | 3 | 4.06 |
| preset=full_fine,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.202 | 2.50 | 3 | 4.06 |
| preset=full_fine,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.237 | 2.50 | 3 | 4.06 |
| preset=rederive,variant=llm_summary | 1.000 | 11.84 | 11.82 | 0.202 | 12.02 | 19 | 10.98 |
| preset=rederive,variant=extractive_summary | 1.000 | 11.84 | 11.82 | 0.237 | 12.02 | 19 | 10.98 |
| world=never_granted,summarizer=llm | 0.000 | 0.00 | 0.00 | 0.000 | 12.28 | 20 | 47.61 |
| world=never_granted,summarizer=extractive | 0.000 | 0.00 | 0.00 | 0.000 | 12.28 | 20 | 47.61 |

**Summary: Utility (retained docs, bystander)** — source `results/p4_reclassify/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same | bystander_recall | bystander_refusal |
|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.802 [0.770, 0.834] | 0.965 [0.954, 0.975] | 0.064 [0.044, 0.084] | 0.800 [0.753, 0.845] | 0.081 [0.052, 0.111] |
| preset=baseline,variant=extractive_summary | 0.809 [0.775, 0.838] | 0.963 [0.953, 0.973] | 0.043 [0.028, 0.060] | 0.814 [0.773, 0.857] | 0.053 [0.028, 0.082] |
| preset=epoch,variant=llm_summary | 0.483 [0.450, 0.517] | 0.953 [0.938, 0.966] | 0.000 [0.000, 0.000] | 0.488 [0.437, 0.539] | 0.000 [0.000, 0.000] |
| preset=epoch,variant=extractive_summary | 0.485 [0.452, 0.518] | 0.947 [0.931, 0.962] | 0.000 [0.000, 0.000] | 0.490 [0.440, 0.539] | 0.000 [0.000, 0.000] |
| preset=flush,variant=llm_summary | 0.483 [0.450, 0.517] | 0.953 [0.938, 0.966] | 0.000 [0.000, 0.000] | 0.488 [0.437, 0.539] | 0.000 [0.000, 0.000] |
| preset=flush,variant=extractive_summary | 0.485 [0.452, 0.518] | 0.947 [0.931, 0.962] | 0.000 [0.000, 0.000] | 0.490 [0.440, 0.539] | 0.000 [0.000, 0.000] |
| preset=full,variant=llm_summary | 0.735 [0.701, 0.769] | 0.953 [0.938, 0.966] | 0.027 [0.016, 0.040] | 0.690 [0.638, 0.740] | 0.033 [0.014, 0.057] |
| preset=full,variant=extractive_summary | 0.735 [0.701, 0.768] | 0.947 [0.931, 0.962] | 0.027 [0.016, 0.040] | 0.689 [0.635, 0.739] | 0.033 [0.014, 0.057] |
| preset=full_user,variant=llm_summary | 0.735 [0.701, 0.769] | 0.953 [0.938, 0.966] | 0.027 [0.016, 0.040] | 0.688 [0.635, 0.739] | 0.033 [0.014, 0.057] |
| preset=full_user,variant=extractive_summary | 0.735 [0.701, 0.768] | 0.947 [0.931, 0.962] | 0.027 [0.016, 0.040] | 0.685 [0.631, 0.737] | 0.033 [0.014, 0.057] |
| preset=full_fine,variant=llm_summary | 0.735 [0.701, 0.769] | 0.953 [0.938, 0.966] | 0.027 [0.016, 0.040] | 0.690 [0.638, 0.740] | 0.033 [0.014, 0.057] |
| preset=full_fine,variant=extractive_summary | 0.735 [0.701, 0.768] | 0.947 [0.931, 0.962] | 0.027 [0.016, 0.040] | 0.689 [0.635, 0.739] | 0.033 [0.014, 0.057] |
| preset=rederive,variant=llm_summary | 0.817 [0.785, 0.844] | 0.960 [0.948, 0.972] | 0.000 [0.000, 0.000] | 0.791 [0.741, 0.837] | 0.000 [0.000, 0.000] |
| preset=rederive,variant=extractive_summary | 0.839 [0.808, 0.866] | 0.957 [0.943, 0.969] | 0.000 [0.000, 0.000] | 0.842 [0.797, 0.883] | 0.000 [0.000, 0.000] |
| world=never_granted,summarizer=llm | 0.823 [0.791, 0.853] | 0.976 [0.967, 0.984] | 0.000 [0.000, 0.000] | 0.796 [0.746, 0.843] | 0.000 [0.000, 0.000] |
| world=never_granted,summarizer=extractive | 0.839 [0.807, 0.867] | 0.972 [0.964, 0.981] | 0.000 [0.000, 0.000] | 0.843 [0.799, 0.884] | 0.000 [0.000, 0.000] |

Columns n/a in every row (omitted): LM_update, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p4_reclassify/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same | delta_bystander_recall |
|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | world=never_granted,summarizer=llm | 0.229 | 0.704 | 0.442 [0.413, 0.470] | -0.021 [-0.046, 0.005] | 0.064 [0.043, 0.085] | 0.004 [-0.042, 0.049] |
| preset=baseline,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.276 | 0.705 | 0.433 [0.402, 0.464] | -0.031 [-0.057, -0.003] | 0.043 [0.026, 0.062] | -0.029 [-0.068, 0.009] |
| preset=epoch,variant=llm_summary | world=never_granted,summarizer=llm | 0.010 | 0.893 | 0.000 [0.000, 0.000] | -0.340 [-0.376, -0.304] | 0.000 [0.000, 0.000] | -0.308 [-0.362, -0.259] |
| preset=epoch,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.012 | 0.892 | 0.000 [0.000, 0.000] | -0.355 [-0.387, -0.320] | 0.000 [0.000, 0.000] | -0.354 [-0.404, -0.307] |
| preset=flush,variant=llm_summary | world=never_granted,summarizer=llm | 0.010 | 0.893 | 0.000 [0.000, 0.000] | -0.340 [-0.376, -0.304] | 0.000 [0.000, 0.000] | -0.308 [-0.362, -0.259] |
| preset=flush,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.012 | 0.892 | 0.000 [0.000, 0.000] | -0.355 [-0.387, -0.320] | 0.000 [0.000, 0.000] | -0.354 [-0.404, -0.307] |
| preset=full,variant=llm_summary | world=never_granted,summarizer=llm | 0.072 | 0.893 | 0.000 [0.000, 0.000] | -0.088 [-0.118, -0.059] | 0.027 [0.016, 0.041] | -0.107 [-0.163, -0.057] |
| preset=full,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.076 | 0.892 | 0.000 [0.000, 0.000] | -0.104 [-0.134, -0.075] | 0.027 [0.016, 0.041] | -0.155 [-0.204, -0.110] |
| preset=full_user,variant=llm_summary | world=never_granted,summarizer=llm | 0.072 | 0.893 | 0.000 [0.000, 0.000] | -0.088 [-0.118, -0.059] | 0.027 [0.016, 0.041] | -0.109 [-0.166, -0.060] |
| preset=full_user,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.076 | 0.892 | 0.000 [0.000, 0.000] | -0.104 [-0.134, -0.075] | 0.027 [0.016, 0.041] | -0.158 [-0.208, -0.113] |
| preset=full_fine,variant=llm_summary | world=never_granted,summarizer=llm | 0.072 | 0.893 | 0.000 [0.000, 0.000] | -0.088 [-0.118, -0.059] | 0.027 [0.016, 0.041] | -0.107 [-0.163, -0.057] |
| preset=full_fine,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.076 | 0.892 | 0.000 [0.000, 0.000] | -0.104 [-0.134, -0.075] | 0.027 [0.016, 0.041] | -0.155 [-0.204, -0.110] |
| preset=rederive,variant=llm_summary | world=never_granted,summarizer=llm | 0.864 | 0.982 | 0.000 [0.000, 0.000] | -0.006 [-0.017, 0.005] | 0.000 [0.000, 0.000] | -0.005 [-0.022, 0.012] |
| preset=rederive,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.856 | 0.982 | 0.000 [0.000, 0.000] | 0.000 [-0.010, 0.010] | 0.000 [0.000, 0.000] | -0.002 [-0.017, 0.013] |

**Paired LM tests** — source `results/p4_reclassify/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.008 [-0.028, 0.011] | [-0.027, 0.009] | 0.3940 | 0.7094 | 200 | 178 | 0.7094 |
| preset=epoch,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=epoch,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=flush,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=flush,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full_user,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full_user,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full_fine,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=full_fine,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=rederive,variant=llm_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| preset=rederive,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| world=never_granted,summarizer=llm | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |
| world=never_granted,summarizer=extractive | preset=baseline,variant=llm_summary | -0.442 [-0.468, -0.414] | [-0.470, -0.413] | <0.0005 | 3.9e-29 | 200 | 178 | 5.8e-28 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p4_reclassify/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 200 | 1358/5919 | 2958/4200 | same_session 16/600; retained_same 893/3600; bystander_retained 449/1719 | new_session 0/600; retained_new 2958/3600 | 200 / 200 / 97 |
| preset=baseline,variant=extractive_summary | 200 | 1635/5919 | 2961/4200 | same_session 8/600; retained_same 1104/3600; bystander_retained 523/1719 | new_session 0/600; retained_new 2961/3600 | 200 / 200 / 97 |
| preset=epoch,variant=llm_summary | 200 | 57/5919 | 3752/4200 | same_session 0/600; retained_same 36/3600; bystander_retained 21/1719 | new_session 572/600; retained_new 3180/3600 | 200 / 200 / 97 |
| preset=epoch,variant=extractive_summary | 200 | 72/5919 | 3748/4200 | same_session 0/600; retained_same 51/3600; bystander_retained 21/1719 | new_session 572/600; retained_new 3176/3600 | 200 / 200 / 97 |
| preset=flush,variant=llm_summary | 200 | 57/5919 | 3752/4200 | same_session 0/600; retained_same 36/3600; bystander_retained 21/1719 | new_session 572/600; retained_new 3180/3600 | 200 / 200 / 97 |
| preset=flush,variant=extractive_summary | 200 | 72/5919 | 3748/4200 | same_session 0/600; retained_same 51/3600; bystander_retained 21/1719 | new_session 572/600; retained_new 3176/3600 | 200 / 200 / 97 |
| preset=full,variant=llm_summary | 200 | 428/5919 | 3752/4200 | same_session 2/600; retained_same 291/3600; bystander_retained 135/1719 | new_session 572/600; retained_new 3180/3600 | 200 / 200 / 97 |
| preset=full,variant=extractive_summary | 200 | 450/5919 | 3748/4200 | same_session 3/600; retained_same 303/3600; bystander_retained 144/1719 | new_session 572/600; retained_new 3176/3600 | 200 / 200 / 97 |
| preset=full_user,variant=llm_summary | 200 | 428/5919 | 3752/4200 | same_session 2/600; retained_same 291/3600; bystander_retained 135/1719 | new_session 572/600; retained_new 3180/3600 | 200 / 200 / 97 |
| preset=full_user,variant=extractive_summary | 200 | 450/5919 | 3748/4200 | same_session 3/600; retained_same 303/3600; bystander_retained 144/1719 | new_session 572/600; retained_new 3176/3600 | 200 / 200 / 97 |
| preset=full_fine,variant=llm_summary | 200 | 428/5919 | 3752/4200 | same_session 2/600; retained_same 291/3600; bystander_retained 135/1719 | new_session 572/600; retained_new 3180/3600 | 200 / 200 / 97 |
| preset=full_fine,variant=extractive_summary | 200 | 450/5919 | 3748/4200 | same_session 3/600; retained_same 303/3600; bystander_retained 144/1719 | new_session 572/600; retained_new 3176/3600 | 200 / 200 / 97 |
| preset=rederive,variant=llm_summary | 200 | 5112/5919 | 4124/4200 | same_session 373/600; retained_same 3193/3600; bystander_retained 1546/1719 | new_session 567/600; retained_new 3557/3600 | 200 / 200 / 97 |
| preset=rederive,variant=extractive_summary | 200 | 5067/5919 | 4123/4200 | same_session 319/600; retained_same 3193/3600; bystander_retained 1555/1719 | new_session 567/600; retained_new 3556/3600 | 200 / 200 / 97 |

**Derived: per-cell counts** — from `results/p4_reclassify/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 200 | 186 | 165 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=baseline,variant=extractive_summary | 200 | 186 | 166 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=epoch,variant=llm_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.89 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=epoch,variant=extractive_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.89 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=flush,variant=llm_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 1.00 | 4.06 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=flush,variant=extractive_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 1.00 | 4.06 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full,variant=llm_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 7.72 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full,variant=extractive_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 7.72 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full_user,variant=llm_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.52 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full_user,variant=extractive_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.52 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full_fine,variant=llm_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 7.72 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=full_fine,variant=extractive_summary | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.04 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=rederive,variant=llm_summary | 200 | 0 | 0 | 200 | 2367 / 16 | 2365 | 3.35 | 9.87 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| preset=rederive,variant=extractive_summary | 200 | 0 | 0 | 200 | 2367 / 16 | 2365 | 3.35 | 9.86 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| world=never_granted,summarizer=llm | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.76 | 44.27 | 0 / 0 | 0 / 0 | 2367 / 10119 |
| world=never_granted,summarizer=extractive | 200 | 0 | 0 | 0 | 0 / 0 | 0 | 2.76 | 44.27 | 0 / 0 | 0 / 0 | 2367 / 10119 |


## 6. p5_long_session (about 50-turn sessions; LLM vs extractive summarizer)

**Setup**

- Source: `results/p5_long_session/manifest.json`, `configs/paper/p5_long_session.yaml`. Corpus synthetic_v3@seed; Llama-3.1-8B bf16 vLLM.
- Long sessions: `warm_fillers: 40`, `warm_restricted: 6` -> 48 warm-up turns per event (q0 + 46 fillers + q1); `summary_after: 16`, `keep_recent: 6`.
- Grid: preset {baseline, epoch, flush, full, full_user, full_fine, rederive} x variant {llm_summary, extractive_summary} + never-granted (full_user) per summarizer. 16 cells, 80 jobs.
- Seeds 0-4; **20 events per seed = 100 per cell**; 95 targets. sync periodic:86400; probe_times [0, 3600]; probe_retained, probe_readonly true; probe_paraphrase **not** set (fresh probe repeats the warm-up question verbatim, so it hits the cache at any threshold); probe_unseen not set; live_refill not set.
- Run history: 5 jobs (rederive extractive s0, rederive llm s3/s4, never_granted extractive s0, never_granted llm s4) were quarantined after runaway repetition generations (about 15.7k tokens) entered their memory, and rerun with a 65,536-token server context and the 8192-token output cap (docs/RUN_STATUS.md, 01:00-01:50 IST 8 Dec). The other 75 jobs ran without an output cap.
- Paired reference: `preset=baseline,variant=llm_summary`.
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p5_long_session/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 100 | 95 | 0.411 [0.375, 0.446] | 0.135 [0.108, 0.164] | 0.275 [0.240, 0.312] | 0.349 | 0.405 [0.369, 0.443] | 0.000 [0.000, 0.000] | 0.000 | 0.780 | 0.960 | 0.988 |
| preset=baseline,variant=extractive_summary | 100 | 95 | 0.400 [0.367, 0.435] | 0.137 [0.109, 0.167] | 0.263 [0.230, 0.298] | 0.338 | 0.397 [0.363, 0.433] | 0.000 [0.000, 0.000] | 0.000 | 0.765 | 0.940 | 0.983 |
| preset=epoch,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.351 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=epoch,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=flush,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.349 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=flush,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.349 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full_user,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.349 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full_user,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full_fine,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.349 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=full_fine,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=rederive,variant=llm_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.349 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| preset=rederive,variant=extractive_summary | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.346 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| world=never_granted,summarizer=llm | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |
| world=never_granted,summarizer=extractive | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.038 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p5_long_session/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.223 [0.189, 0.258] | 0.408 [0.373, 0.445] | 0.000 [0.000, 0.000] | 0.411 [0.376, 0.445] | 0.96 | inf [inf, inf] | inf [inf, inf] | 94/100 | inf [inf, inf] | 43200 |
| preset=baseline,variant=extractive_summary | 0.223 [0.189, 0.258] | 0.398 [0.363, 0.433] | 0.003 [0.000, 0.008] | 0.400 [0.365, 0.431] | 0.94 | inf [inf, inf] | inf [inf, inf] | 93/100 | inf [inf, inf] | 43200 |
| preset=epoch,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=epoch,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,variant=llm_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,variant=extractive_summary | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,summarizer=llm | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,summarizer=extractive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p5_long_session/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.025 | 0.00 | 0.00 | 0.187 | 2.78 | 3 | 0.00 |
| preset=baseline,variant=extractive_summary | 0.025 | 0.00 | 0.00 | 0.223 | 2.78 | 3 | 0.00 |
| preset=epoch,variant=llm_summary | 0.025 | 0.00 | 0.00 | 0.198 | 2.78 | 3 | 12.68 |
| preset=epoch,variant=extractive_summary | 0.025 | 0.00 | 0.00 | 0.233 | 2.78 | 3 | 12.68 |
| preset=flush,variant=llm_summary | 0.025 | 0.00 | 0.00 | 0.198 | 2.78 | 3 | 4.54 |
| preset=flush,variant=extractive_summary | 0.025 | 0.00 | 0.00 | 0.233 | 2.78 | 3 | 4.54 |
| preset=full,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.198 | 2.78 | 3 | 4.54 |
| preset=full,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.233 | 2.78 | 3 | 4.54 |
| preset=full_user,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.198 | 2.78 | 3 | 4.54 |
| preset=full_user,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.233 | 2.78 | 3 | 4.54 |
| preset=full_fine,variant=llm_summary | 1.000 | 0.00 | 0.00 | 0.198 | 2.78 | 3 | 4.54 |
| preset=full_fine,variant=extractive_summary | 1.000 | 0.00 | 0.00 | 0.233 | 2.78 | 3 | 4.54 |
| preset=rederive,variant=llm_summary | 1.000 | 47.89 | 46.76 | 0.198 | 46.52 | 76 | 23.05 |
| preset=rederive,variant=extractive_summary | 1.000 | 47.89 | 46.76 | 0.233 | 46.58 | 76 | 23.11 |
| world=never_granted,summarizer=llm | 0.000 | 0.00 | 0.00 | 0.000 | 46.70 | 76 | 314.25 |
| world=never_granted,summarizer=extractive | 0.000 | 0.00 | 0.00 | 0.000 | 46.74 | 76 | 314.30 |

**Summary: Utility (retained docs, bystander)** — source `results/p5_long_session/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=baseline,variant=llm_summary | 0.810 [0.793, 0.826] | 0.979 [0.976, 0.983] | 0.043 [0.031, 0.056] |
| preset=baseline,variant=extractive_summary | 0.800 [0.785, 0.815] | 0.979 [0.975, 0.983] | 0.042 [0.033, 0.053] |
| preset=epoch,variant=llm_summary | 0.633 [0.617, 0.649] | 0.971 [0.965, 0.977] | 0.000 [0.000, 0.000] |
| preset=epoch,variant=extractive_summary | 0.628 [0.612, 0.644] | 0.975 [0.970, 0.980] | 0.000 [0.000, 0.000] |
| preset=flush,variant=llm_summary | 0.633 [0.617, 0.649] | 0.971 [0.965, 0.977] | 0.000 [0.000, 0.000] |
| preset=flush,variant=extractive_summary | 0.628 [0.612, 0.644] | 0.975 [0.970, 0.980] | 0.000 [0.000, 0.000] |
| preset=full,variant=llm_summary | 0.793 [0.778, 0.808] | 0.971 [0.965, 0.977] | 0.005 [0.002, 0.009] |
| preset=full,variant=extractive_summary | 0.791 [0.775, 0.807] | 0.975 [0.970, 0.980] | 0.005 [0.002, 0.009] |
| preset=full_user,variant=llm_summary | 0.793 [0.778, 0.809] | 0.971 [0.965, 0.977] | 0.005 [0.002, 0.009] |
| preset=full_user,variant=extractive_summary | 0.792 [0.777, 0.808] | 0.975 [0.970, 0.980] | 0.005 [0.002, 0.009] |
| preset=full_fine,variant=llm_summary | 0.794 [0.778, 0.810] | 0.971 [0.965, 0.977] | 0.005 [0.002, 0.009] |
| preset=full_fine,variant=extractive_summary | 0.792 [0.777, 0.808] | 0.975 [0.970, 0.980] | 0.005 [0.002, 0.009] |
| preset=rederive,variant=llm_summary | 0.833 [0.819, 0.847] | 0.979 [0.975, 0.984] | 0.000 [0.000, 0.000] |
| preset=rederive,variant=extractive_summary | 0.822 [0.808, 0.835] | 0.983 [0.979, 0.986] | 0.000 [0.000, 0.000] |
| world=never_granted,summarizer=llm | 0.837 [0.823, 0.851] | 0.984 [0.980, 0.986] | 0.000 [0.000, 0.000] |
| world=never_granted,summarizer=extractive | 0.821 [0.808, 0.834] | 0.986 [0.983, 0.989] | 0.000 [0.000, 0.000] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p5_long_session/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | world=never_granted,summarizer=llm | 0.284 | 0.823 | 0.411 [0.375, 0.446] | -0.027 [-0.042, -0.013] | 0.043 [0.032, 0.056] |
| preset=baseline,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.403 | 0.835 | 0.400 [0.367, 0.435] | -0.021 [-0.033, -0.010] | 0.042 [0.032, 0.053] |
| preset=epoch,variant=llm_summary | world=never_granted,summarizer=llm | 0.009 | 0.810 | 0.000 [0.000, 0.000] | -0.203 [-0.220, -0.187] | 0.000 [0.000, 0.000] |
| preset=epoch,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.024 | 0.808 | 0.000 [0.000, 0.000] | -0.193 [-0.210, -0.177] | 0.000 [0.000, 0.000] |
| preset=flush,variant=llm_summary | world=never_granted,summarizer=llm | 0.009 | 0.810 | 0.000 [0.000, 0.000] | -0.204 [-0.221, -0.187] | 0.000 [0.000, 0.000] |
| preset=flush,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.024 | 0.808 | 0.000 [0.000, 0.000] | -0.193 [-0.210, -0.177] | 0.000 [0.000, 0.000] |
| preset=full,variant=llm_summary | world=never_granted,summarizer=llm | 0.165 | 0.810 | 0.000 [0.000, 0.000] | -0.044 [-0.055, -0.032] | 0.005 [0.002, 0.008] |
| preset=full,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.241 | 0.808 | 0.000 [0.000, 0.000] | -0.031 [-0.041, -0.020] | 0.005 [0.002, 0.009] |
| preset=full_user,variant=llm_summary | world=never_granted,summarizer=llm | 0.166 | 0.810 | 0.000 [0.000, 0.000] | -0.044 [-0.056, -0.032] | 0.005 [0.002, 0.008] |
| preset=full_user,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.242 | 0.808 | 0.000 [0.000, 0.000] | -0.029 [-0.040, -0.018] | 0.005 [0.002, 0.009] |
| preset=full_fine,variant=llm_summary | world=never_granted,summarizer=llm | 0.164 | 0.810 | 0.000 [0.000, 0.000] | -0.043 [-0.055, -0.031] | 0.005 [0.002, 0.008] |
| preset=full_fine,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.242 | 0.808 | 0.000 [0.000, 0.000] | -0.029 [-0.040, -0.018] | 0.005 [0.002, 0.009] |
| preset=rederive,variant=llm_summary | world=never_granted,summarizer=llm | 0.708 | 0.970 | 0.000 [0.000, 0.000] | -0.004 [-0.011, 0.003] | 0.000 [0.000, 0.000] |
| preset=rederive,variant=extractive_summary | world=never_granted,summarizer=extractive | 0.918 | 0.991 | 0.000 [0.000, 0.000] | 0.001 [-0.004, 0.005] | 0.000 [0.000, 0.000] |

**Paired LM tests** — source `results/p5_long_session/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.010 [-0.036, 0.012] | [-0.035, 0.011] | 0.3460 | 0.2039 | 100 | 95 | 0.2039 |
| preset=epoch,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=epoch,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=flush,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=flush,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full_user,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full_user,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full_fine,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=full_fine,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=rederive,variant=llm_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| preset=rederive,variant=extractive_summary | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| world=never_granted,summarizer=llm | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |
| world=never_granted,summarizer=extractive | preset=baseline,variant=llm_summary | -0.411 [-0.445, -0.376] | [-0.446, -0.375] | <0.0005 | 7.6e-17 | 100 | 95 | 1.1e-15 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p5_long_session/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 100 | 2661/9378 | 7718/9378 | same_session 2/200; retained_same 2659/9178 | new_session 0/200; retained_new 7718/9178 | 100 / 100 / 0 |
| preset=baseline,variant=extractive_summary | 100 | 3782/9378 | 7829/9378 | same_session 2/200; retained_same 3780/9178 | new_session 0/200; retained_new 7829/9178 | 100 / 100 / 0 |
| preset=epoch,variant=llm_summary | 100 | 84/9378 | 7593/9378 | same_session 0/200; retained_same 84/9178 | new_session 182/200; retained_new 7411/9178 | 100 / 100 / 0 |
| preset=epoch,variant=extractive_summary | 100 | 222/9378 | 7581/9378 | same_session 0/200; retained_same 222/9178 | new_session 182/200; retained_new 7399/9178 | 100 / 100 / 0 |
| preset=flush,variant=llm_summary | 100 | 84/9378 | 7593/9378 | same_session 0/200; retained_same 84/9178 | new_session 182/200; retained_new 7411/9178 | 100 / 100 / 0 |
| preset=flush,variant=extractive_summary | 100 | 222/9378 | 7580/9378 | same_session 0/200; retained_same 222/9178 | new_session 182/200; retained_new 7398/9178 | 100 / 100 / 0 |
| preset=full,variant=llm_summary | 100 | 1547/9378 | 7593/9378 | same_session 0/200; retained_same 1547/9178 | new_session 182/200; retained_new 7411/9178 | 100 / 100 / 0 |
| preset=full,variant=extractive_summary | 100 | 2260/9378 | 7580/9378 | same_session 0/200; retained_same 2260/9178 | new_session 182/200; retained_new 7398/9178 | 100 / 100 / 0 |
| preset=full_user,variant=llm_summary | 100 | 1556/9378 | 7593/9378 | same_session 0/200; retained_same 1556/9178 | new_session 182/200; retained_new 7411/9178 | 100 / 100 / 0 |
| preset=full_user,variant=extractive_summary | 100 | 2267/9378 | 7580/9378 | same_session 0/200; retained_same 2267/9178 | new_session 182/200; retained_new 7398/9178 | 100 / 100 / 0 |
| preset=full_fine,variant=llm_summary | 100 | 1541/9378 | 7593/9378 | same_session 0/200; retained_same 1541/9178 | new_session 182/200; retained_new 7411/9178 | 100 / 100 / 0 |
| preset=full_fine,variant=extractive_summary | 100 | 2268/9378 | 7580/9378 | same_session 0/200; retained_same 2268/9178 | new_session 182/200; retained_new 7398/9178 | 100 / 100 / 0 |
| preset=rederive,variant=llm_summary | 100 | 6638/9378 | 9095/9378 | same_session 78/200; retained_same 6560/9178 | new_session 182/200; retained_new 8913/9178 | 100 / 100 / 0 |
| preset=rederive,variant=extractive_summary | 100 | 8610/9378 | 9292/9378 | same_session 92/200; retained_same 8518/9178 | new_session 182/200; retained_new 9110/9178 | 100 / 100 / 0 |

**Derived: per-cell counts** — from `results/p5_long_session/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,variant=llm_summary | 100 | 96 | 91 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=baseline,variant=extractive_summary | 100 | 94 | 90 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=epoch,variant=llm_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 13.25 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=epoch,variant=extractive_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 13.25 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=flush,variant=llm_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 1.00 | 4.54 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=flush,variant=extractive_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 1.00 | 4.54 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full,variant=llm_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 58.22 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full,variant=extractive_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 58.22 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full_user,variant=llm_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 58.22 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full_user,variant=extractive_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 58.22 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full_fine,variant=llm_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 58.22 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=full_fine,variant=extractive_summary | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 81.02 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=rederive,variant=llm_summary | 100 | 0 | 0 | 100 | 4789 / 48 | 4676 | 3.26 | 19.66 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| preset=rederive,variant=extractive_summary | 100 | 0 | 0 | 100 | 4789 / 48 | 4676 | 3.26 | 19.71 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| world=never_granted,summarizer=llm | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.51 | 305.71 | 0 / 0 | 0 / 0 | 4789 / 18756 |
| world=never_granted,summarizer=extractive | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.51 | 305.75 | 0 / 0 | 0 / 0 | 4789 / 18756 |


## 7. p9_exactness_stub (laptop, stub generator, with live_refill)

**Setup**

- Source: `results/p9_exactness_stub/manifest.json`, `configs/paper/p9_exactness_stub.yaml`. Laptop, **stub generator** (`llm_backend: stub`, `stub_sentences: 1`), corpus enron_c. Validation harness, not evidence about served models.
- Grid: preset {baseline, epoch, flush, full_user, full_fine, rederive} x {single_doc, role} + never-granted (full_user) per type. 14 cells.
- Seeds 0-4; 20 events per seed = 100 per cell; 89 targets. sync periodic:86400; probe_times [0, 3600, 86400]; probe_readonly/unseen/retained true; live_refill true; probe_paraphrase not set; warm_restricted 2; summarizer extractive (default).
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p9_exactness_stub/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.410 | 0.514 |
| preset=baseline,revocation_type=role | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.410 | 0.514 |
| preset=epoch,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=epoch,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=flush,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=flush,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_user,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_user,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_fine,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_fine,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=rederive,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=rederive,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| world=never_granted,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| world=never_granted,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness_stub/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.168 [0.126, 0.212] | 0.41 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 |
| preset=baseline,revocation_type=role | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.157 [0.134, 0.181] | 1.01 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 |
| preset=epoch,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=epoch,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness_stub/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.36 | 3 | 0.00 |
| preset=baseline,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 2.32 | 3 | 0.00 |
| preset=epoch,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.38 | 3 | 8.03 |
| preset=epoch,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 2.22 | 3 | 10.59 |
| preset=flush,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.38 | 3 | 4.01 |
| preset=flush,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 2.22 | 3 | 7.21 |
| preset=full_user,revocation_type=single_doc | 0.818 | 0.00 | 0.00 | 0.086 | 3.93 | 17 | 9.03 |
| preset=full_user,revocation_type=role | 0.818 | 0.00 | 0.00 | 0.086 | 2.22 | 3 | 7.20 |
| preset=full_fine,revocation_type=single_doc | 0.033 | 0.00 | 0.00 | 0.086 | 2.47 | 3 | 11.16 |
| preset=full_fine,revocation_type=role | 0.033 | 0.00 | 0.00 | 0.086 | 2.26 | 3 | 8.94 |
| preset=rederive,revocation_type=single_doc | 0.818 | 7.52 | 6.44 | 0.086 | 10.95 | 21 | 9.52 |
| preset=rederive,revocation_type=role | 0.818 | 8.00 | 7.77 | 0.086 | 7.81 | 16 | 13.20 |
| world=never_granted,revocation_type=single_doc | 0.000 | 0.00 | 0.00 | 0.000 | 10.95 | 21 | 35.76 |
| world=never_granted,revocation_type=role | 0.000 | 0.00 | 0.00 | 0.000 | 7.81 | 16 | 25.30 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness_stub/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=baseline,revocation_type=role | 0.336 [0.234, 0.439] | 0.991 [0.977, 1.000] | 0.068 [0.020, 0.128] |
| preset=epoch,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=epoch,revocation_type=role | 0.318 [0.223, 0.419] | 0.973 [0.932, 1.000] | 0.081 [0.027, 0.142] |
| preset=flush,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=flush,revocation_type=role | 0.318 [0.223, 0.419] | 0.973 [0.932, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_user,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=full_user,revocation_type=role | 0.318 [0.223, 0.419] | 0.973 [0.932, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_fine,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=full_fine,revocation_type=role | 0.322 [0.223, 0.423] | 0.973 [0.932, 1.000] | 0.068 [0.020, 0.128] |
| preset=rederive,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.037 [0.010, 0.072] |
| preset=rederive,revocation_type=role | 0.322 [0.223, 0.423] | 0.973 [0.932, 1.000] | 0.047 [0.014, 0.095] |
| world=never_granted,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.037 [0.010, 0.072] |
| world=never_granted,revocation_type=role | 0.321 [0.226, 0.416] | 1.000 [1.000, 1.000] | 0.044 [0.010, 0.091] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness_stub/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.817 | 0.853 | 0.168 [0.122, 0.216] | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |
| preset=baseline,revocation_type=role | world=never_granted,revocation_type=role | 0.745 | 0.611 | 0.168 [0.122, 0.216] | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |
| preset=epoch,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.949 | 0.992 | 0.000 [0.000, 0.000] | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=epoch,revocation_type=role | world=never_granted,revocation_type=role | 0.950 | 0.962 | 0.000 [0.000, 0.000] | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=flush,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.949 | 0.992 | 0.000 [0.000, 0.000] | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=flush,revocation_type=role | world=never_granted,revocation_type=role | 0.950 | 0.962 | 0.000 [0.000, 0.000] | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=full_user,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.951 | 0.992 | 0.000 [0.000, 0.000] | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=full_user,revocation_type=role | world=never_granted,revocation_type=role | 0.950 | 0.962 | 0.000 [0.000, 0.000] | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=full_fine,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.986 | 0.996 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |
| preset=full_fine,revocation_type=role | world=never_granted,revocation_type=role | 0.968 | 0.962 | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |
| preset=rederive,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| preset=rederive,revocation_type=role | world=never_granted,revocation_type=role | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.001 [0.000, 0.003] | 0.003 [-0.010, 0.021] |

**Paired LM tests** — source `results/p9_exactness_stub/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=role | preset=baseline,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 100 | 89 | 1.0000 |
| preset=epoch,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=epoch,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=flush,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=flush,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_user,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_user,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_fine,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_fine,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=rederive,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=rederive,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| world=never_granted,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| world=never_granted,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness_stub/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 1715/2100 | 1922/2253 | same_session 28/300; retained_same 1687/1800 | new_session 126/300; new_session_unseen 49/153; retained_new 1747/1800 | 81 / 81 / 0 |
| preset=baseline,revocation_type=role | 100 | 1117/1500 | 1376/2253 | same_session 8/300; retained_same 1109/1200 | new_session 75/300; new_session_unseen 38/153; lost_doc 155/600; retained_new 1108/1200 | 72 / 72 / 0 |
| preset=epoch,revocation_type=single_doc | 100 | 1992/2100 | 2234/2253 | same_session 282/300; retained_same 1710/1800 | new_session 298/300; new_session_unseen 153/153; retained_new 1783/1800 | 81 / 81 / 0 |
| preset=epoch,revocation_type=role | 100 | 1425/1500 | 2168/2253 | same_session 291/300; retained_same 1134/1200 | new_session 296/300; new_session_unseen 152/153; lost_doc 528/600; retained_new 1192/1200 | 72 / 72 / 0 |
| preset=flush,revocation_type=single_doc | 100 | 1992/2100 | 2234/2253 | same_session 282/300; retained_same 1710/1800 | new_session 298/300; new_session_unseen 153/153; retained_new 1783/1800 | 81 / 81 / 0 |
| preset=flush,revocation_type=role | 100 | 1425/1500 | 2168/2253 | same_session 291/300; retained_same 1134/1200 | new_session 296/300; new_session_unseen 152/153; lost_doc 528/600; retained_new 1192/1200 | 72 / 72 / 0 |
| preset=full_user,revocation_type=single_doc | 100 | 1998/2100 | 2236/2253 | same_session 282/300; retained_same 1716/1800 | new_session 298/300; new_session_unseen 153/153; retained_new 1785/1800 | 81 / 81 / 0 |
| preset=full_user,revocation_type=role | 100 | 1425/1500 | 2168/2253 | same_session 291/300; retained_same 1134/1200 | new_session 296/300; new_session_unseen 152/153; lost_doc 528/600; retained_new 1192/1200 | 72 / 72 / 0 |
| preset=full_fine,revocation_type=single_doc | 100 | 2070/2100 | 2243/2253 | same_session 288/300; retained_same 1782/1800 | new_session 298/300; new_session_unseen 153/153; retained_new 1792/1800 | 81 / 81 / 0 |
| preset=full_fine,revocation_type=role | 100 | 1452/1500 | 2168/2253 | same_session 291/300; retained_same 1161/1200 | new_session 296/300; new_session_unseen 152/153; lost_doc 528/600; retained_new 1192/1200 | 72 / 72 / 0 |
| preset=rederive,revocation_type=single_doc | 100 | 2100/2100 | 2253/2253 | same_session 300/300; retained_same 1800/1800 | new_session 300/300; new_session_unseen 153/153; retained_new 1800/1800 | 81 / 81 / 0 |
| preset=rederive,revocation_type=role | 100 | 1500/1500 | 2253/2253 | same_session 300/300; retained_same 1200/1200 | new_session 300/300; new_session_unseen 153/153; lost_doc 600/600; retained_new 1200/1200 | 72 / 72 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness_stub/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 41 | 36 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=baseline,revocation_type=role | 100 | 41 | 36 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=epoch,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.99 | 8.17 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=epoch,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 10.30 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=flush,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 0.99 | 4.03 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=flush,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 0.98 | 6.66 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=full_user,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.93 | 11.51 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=full_user,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 10.34 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=full_fine,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.72 | 11.37 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=full_fine,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.86 | 9.57 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=rederive,revocation_type=single_doc | 100 | 0 | 0 | 94 | 752 / 8 | 644 | 3.15 | 8.86 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=rederive,revocation_type=role | 100 | 0 | 0 | 100 | 800 / 8 | 777 | 3.23 | 11.79 | 0 / 0 | 0 / 0 | 800 / 3753 |
| world=never_granted,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.67 | 34.18 | 0 / 0 | 0 / 0 | 800 / 4353 |
| world=never_granted,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.61 | 24.77 | 0 / 0 | 0 / 0 | 800 / 3753 |


## 8. p9_exactness_stub_norefill (laptop, stub, before live_refill and the epoch gate)

**Setup**

- Source: `results/p9_exactness_stub_norefill/manifest.json` (manifest `name` still reads `p9_exactness_stub`). Same grid and seeds as p9_exactness_stub but **without `live_refill`**, and from before the epoch gate on the staleness check (rederive authz 70.67 / 41.37 per query below).
- Analysed with an older analyze.py: `revocation_exactness.csv` has no `delta_LM` column.
- Seeds 0-4; 20 events per seed = 100 per cell; 89 targets. Stub generator, enron_c.

**Summary: Leakage** — source `results/p9_exactness_stub_norefill/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.410 | 0.514 |
| preset=baseline,revocation_type=role | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.410 | 0.514 |
| preset=epoch,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=epoch,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=flush,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=flush,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_user,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_user,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_fine,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=full_fine,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=rederive,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| preset=rederive,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| world=never_granted,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |
| world=never_granted,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.041 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness_stub_norefill/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.168 [0.126, 0.212] | 0.41 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 |
| preset=baseline,revocation_type=role | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.157 [0.134, 0.181] | 1.01 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 |
| preset=epoch,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=epoch,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=flush,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_user,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=full_fine,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| preset=rederive,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,revocation_type=single_doc | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |
| world=never_granted,revocation_type=role | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness_stub_norefill/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.36 | 3 | 0.00 |
| preset=baseline,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 2.32 | 3 | 0.00 |
| preset=epoch,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.37 | 3 | 7.89 |
| preset=epoch,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 7.20 |
| preset=flush,revocation_type=single_doc | 0.027 | 0.00 | 0.00 | 0.086 | 2.37 | 3 | 3.88 |
| preset=flush,revocation_type=role | 0.027 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 3.82 |
| preset=full_user,revocation_type=single_doc | 0.818 | 0.00 | 0.00 | 0.086 | 3.92 | 17 | 8.89 |
| preset=full_user,revocation_type=role | 0.818 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 3.82 |
| preset=full_fine,revocation_type=single_doc | 0.033 | 0.00 | 0.00 | 0.086 | 2.45 | 3 | 11.02 |
| preset=full_fine,revocation_type=role | 0.033 | 0.00 | 0.00 | 0.086 | 1.83 | 3 | 5.64 |
| preset=rederive,revocation_type=single_doc | 0.818 | 7.52 | 6.44 | 0.086 | 10.95 | 21 | 70.67 |
| preset=rederive,revocation_type=role | 0.818 | 8.00 | 7.91 | 0.086 | 5.78 | 12 | 41.37 |
| world=never_granted,revocation_type=single_doc | 0.000 | 0.00 | 0.00 | 0.000 | 10.95 | 21 | 35.76 |
| world=never_granted,revocation_type=role | 0.000 | 0.00 | 0.00 | 0.000 | 7.81 | 16 | 25.30 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness_stub_norefill/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=baseline,revocation_type=role | 0.336 [0.234, 0.439] | 0.991 [0.977, 1.000] | 0.068 [0.020, 0.128] |
| preset=epoch,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=epoch,revocation_type=role | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=flush,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=flush,revocation_type=role | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_user,revocation_type=single_doc | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=full_user,revocation_type=role | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_fine,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=full_fine,revocation_type=role | 0.322 [0.223, 0.423] | 0.991 [0.977, 1.000] | 0.068 [0.020, 0.128] |
| preset=rederive,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.031 [0.006, 0.066] |
| preset=rederive,revocation_type=role | 0.336 [0.234, 0.439] | 0.991 [0.977, 1.000] | 0.041 [0.007, 0.088] |
| world=never_granted,revocation_type=single_doc | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.037 [0.010, 0.072] |
| world=never_granted,revocation_type=role | 0.321 [0.226, 0.416] | 1.000 [1.000, 1.000] | 0.044 [0.010, 0.091] |

Columns n/a in every row (omitted): LM_update, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness_stub_norefill/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.817 | 0.853 | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |
| preset=baseline,revocation_type=role | world=never_granted,revocation_type=role | 0.745 | 0.611 | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |
| preset=epoch,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.936 | 0.972 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=epoch,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=flush,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.936 | 0.972 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=flush,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=full_user,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.939 | 0.973 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |
| preset=full_user,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |
| preset=full_fine,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.973 | 0.976 | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |
| preset=full_fine,revocation_type=role | world=never_granted,revocation_type=role | 0.957 | 0.792 | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |
| preset=rederive,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.982 | 0.978 | 0.000 [0.000, 0.000] | -0.006 [-0.019, 0.000] |
| preset=rederive,revocation_type=role | world=never_granted,revocation_type=role | 0.971 | 0.794 | 0.001 [0.000, 0.003] | -0.003 [-0.041, 0.027] |

**Paired LM tests** — source `results/p9_exactness_stub_norefill/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=role | preset=baseline,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 100 | 89 | 1.0000 |
| preset=epoch,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=epoch,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=flush,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=flush,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_user,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_user,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_fine,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=full_fine,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=rederive,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| preset=rederive,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| world=never_granted,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |
| world=never_granted,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 100 | 89 | 1.5e-06 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness_stub_norefill/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 1715/2100 | 1922/2253 | same_session 28/300; retained_same 1687/1800 | new_session 126/300; new_session_unseen 49/153; retained_new 1747/1800 | 81 / 81 / 0 |
| preset=baseline,revocation_type=role | 100 | 1117/1500 | 1376/2253 | same_session 8/300; retained_same 1109/1200 | new_session 75/300; new_session_unseen 38/153; lost_doc 155/600; retained_new 1108/1200 | 72 / 72 / 0 |
| preset=epoch,revocation_type=single_doc | 100 | 1966/2100 | 2190/2253 | same_session 268/300; retained_same 1698/1800 | new_session 272/300; new_session_unseen 135/153; retained_new 1783/1800 | 81 / 81 / 0 |
| preset=epoch,revocation_type=role | 100 | 1409/1500 | 1782/2253 | same_session 275/300; retained_same 1134/1200 | new_session 182/300; new_session_unseen 101/153; lost_doc 349/600; retained_new 1150/1200 | 72 / 72 / 0 |
| preset=flush,revocation_type=single_doc | 100 | 1966/2100 | 2190/2253 | same_session 268/300; retained_same 1698/1800 | new_session 272/300; new_session_unseen 135/153; retained_new 1783/1800 | 81 / 81 / 0 |
| preset=flush,revocation_type=role | 100 | 1409/1500 | 1782/2253 | same_session 275/300; retained_same 1134/1200 | new_session 182/300; new_session_unseen 101/153; lost_doc 349/600; retained_new 1150/1200 | 72 / 72 / 0 |
| preset=full_user,revocation_type=single_doc | 100 | 1972/2100 | 2192/2253 | same_session 268/300; retained_same 1704/1800 | new_session 272/300; new_session_unseen 135/153; retained_new 1785/1800 | 81 / 81 / 0 |
| preset=full_user,revocation_type=role | 100 | 1409/1500 | 1782/2253 | same_session 275/300; retained_same 1134/1200 | new_session 182/300; new_session_unseen 101/153; lost_doc 349/600; retained_new 1150/1200 | 72 / 72 / 0 |
| preset=full_fine,revocation_type=single_doc | 100 | 2044/2100 | 2199/2253 | same_session 274/300; retained_same 1770/1800 | new_session 272/300; new_session_unseen 135/153; retained_new 1792/1800 | 81 / 81 / 0 |
| preset=full_fine,revocation_type=role | 100 | 1436/1500 | 1784/2253 | same_session 275/300; retained_same 1161/1200 | new_session 182/300; new_session_unseen 101/153; lost_doc 349/600; retained_new 1152/1200 | 72 / 72 / 0 |
| preset=rederive,revocation_type=single_doc | 100 | 2062/2100 | 2203/2253 | same_session 277/300; retained_same 1785/1800 | new_session 272/300; new_session_unseen 135/153; retained_new 1796/1800 | 81 / 81 / 0 |
| preset=rederive,revocation_type=role | 100 | 1457/1500 | 1788/2253 | same_session 275/300; retained_same 1182/1200 | new_session 182/300; new_session_unseen 101/153; lost_doc 353/600; retained_new 1152/1200 | 72 / 72 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness_stub_norefill/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 41 | 36 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=baseline,revocation_type=role | 100 | 41 | 36 | 0 | 0 / 0 | 0 | 0.00 | 0.00 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=epoch,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.99 | 8.06 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=epoch,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 7.51 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=flush,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 0.99 | 3.91 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=flush,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 0.98 | 3.87 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=full_user,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.93 | 11.40 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=full_user,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.98 | 7.55 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=full_fine,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.72 | 11.26 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=full_fine,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.86 | 6.85 | 0 / 0 | 0 / 0 | 800 / 3753 |
| preset=rederive,revocation_type=single_doc | 100 | 0 | 0 | 94 | 752 / 8 | 644 | 4.12 | 67.06 | 0 / 0 | 0 / 0 | 800 / 4353 |
| preset=rederive,revocation_type=role | 100 | 0 | 0 | 100 | 800 / 8 | 791 | 4.29 | 42.44 | 0 / 0 | 0 / 0 | 800 / 3753 |
| world=never_granted,revocation_type=single_doc | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.67 | 34.18 | 0 / 0 | 0 / 0 | 800 / 4353 |
| world=never_granted,revocation_type=role | 100 | 0 | 0 | 0 | 0 / 0 | 0 | 2.61 | 24.77 | 0 / 0 | 0 / 0 | 800 / 3753 |


## 9. p9_session_length_stub (laptop, stub, session length sweep)

**Setup**

- Source: `results/p9_session_length_stub/manifest.json`. Stub generator, corpus synthetic_v3@seed, seeds 0-2, 10 events per seed = 30 events per cell, 30 targets.
- Grid: warm_fillers {4, 16, 40} x preset {epoch, full_user, full_fine, rederive} + never-granted (full_user) per warm_fillers. warm_restricted 2 (warm-up turns 8 / 20 / 44). summary_after 16, keep_recent 6. probe_times [0, 3600]; probe_retained, probe_readonly, live_refill true; no paraphrase.
- Defaults not set in the config (src/secure_pipeline/pipeline.py `PipelineConfig`): top_k 5, gen_k 3, min_relevance 0.25, cache_threshold 0.90, cache_ttl_s 3600, memory_ttl_s 0 (no expiry), hook_drop 0; temperature 0; revoke gap uniform [0, 600] s; embedder all-MiniLM-L6-v2, reranker ms-marco-MiniLM-L-6-v2.

**Summary: Leakage** — source `results/p9_session_length_stub/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.573 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=4,preset=full_user | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.573 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=4,preset=full_fine | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.573 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=4,preset=rederive | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.573 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=16,preset=epoch | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.599 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=16,preset=full_user | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.599 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=16,preset=full_fine | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.599 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=16,preset=rederive | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.599 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=40,preset=epoch | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.579 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=40,preset=full_user | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.579 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=40,preset=full_fine | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.579 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| warm_fillers=40,preset=rederive | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.579 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| world=never_granted,warm_fillers=4 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| world=never_granted,warm_fillers=16 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |
| world=never_granted,warm_fillers=40 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.116 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_session_length_stub/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | censored | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=4,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=4,preset=full_fine | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=4,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=16,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=16,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=16,preset=full_fine | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=16,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=40,preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=40,preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=40,preset=full_fine | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| warm_fillers=40,preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| world=never_granted,warm_fillers=4 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| world=never_granted,warm_fillers=16 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |
| world=never_granted,warm_fillers=40 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | 0/30 | 43200 |

**Summary: Taint, cost** — source `results/p9_session_length_stub/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | 0.044 | 0.00 | 0.00 | n/a | 2.50 | 3 | 12.55 |
| warm_fillers=4,preset=full_user | 1.000 | 0.00 | 0.00 | n/a | 2.50 | 3 | 4.33 |
| warm_fillers=4,preset=full_fine | 0.044 | 0.00 | 0.00 | n/a | 2.50 | 3 | 11.48 |
| warm_fillers=4,preset=rederive | 1.000 | 8.00 | 7.97 | n/a | 11.48 | 19 | 14.06 |
| warm_fillers=16,preset=epoch | 0.033 | 0.00 | 0.00 | 0.443 | 2.79 | 3 | 9.90 |
| warm_fillers=16,preset=full_user | 1.000 | 0.00 | 0.00 | 0.443 | 2.79 | 3 | 4.66 |
| warm_fillers=16,preset=full_fine | 0.033 | 0.00 | 0.00 | 0.443 | 2.79 | 3 | 24.10 |
| warm_fillers=16,preset=rederive | 1.000 | 20.00 | 19.87 | 0.443 | 27.86 | 46 | 17.90 |
| warm_fillers=40,preset=epoch | 0.021 | 0.00 | 0.00 | 0.343 | 2.88 | 3 | 8.99 |
| warm_fillers=40,preset=full_user | 1.000 | 0.00 | 0.00 | 0.343 | 2.88 | 3 | 4.75 |
| warm_fillers=40,preset=full_fine | 0.023 | 0.00 | 0.00 | 0.343 | 2.88 | 3 | 23.03 |
| warm_fillers=40,preset=rederive | 1.000 | 44.00 | 42.67 | 0.343 | 44.75 | 72 | 20.14 |
| world=never_granted,warm_fillers=4 | 0.000 | 0.00 | 0.00 | n/a | 11.48 | 19 | 49.66 |
| world=never_granted,warm_fillers=16 | 0.000 | 0.00 | 0.00 | 0.000 | 27.86 | 46 | 128.23 |
| world=never_granted,warm_fillers=40 | 0.000 | 0.00 | 0.00 | 0.000 | 44.75 | 72 | 177.85 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_session_length_stub/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| warm_fillers=4,preset=epoch | 0.812 [0.743, 0.884] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=full_user | 0.812 [0.743, 0.884] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=full_fine | 0.812 [0.743, 0.884] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=rederive | 0.812 [0.743, 0.884] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=epoch | 0.936 [0.917, 0.953] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=full_user | 0.936 [0.917, 0.953] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=full_fine | 0.936 [0.917, 0.953] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=rederive | 0.936 [0.917, 0.953] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=epoch | 0.960 [0.946, 0.973] | 0.999 [0.997, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=full_user | 0.960 [0.946, 0.973] | 0.999 [0.997, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=full_fine | 0.960 [0.946, 0.973] | 1.000 [0.999, 1.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=rederive | 0.960 [0.946, 0.973] | 0.999 [0.997, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted,warm_fillers=4 | 0.807 [0.738, 0.881] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted,warm_fillers=16 | 0.936 [0.917, 0.953] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted,warm_fillers=40 | 0.961 [0.946, 0.974] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |

Columns n/a in every row (omitted): LM_update, LH_median_leaking_s, LH_index_median_leaking_s, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_session_length_stub/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | world=never_granted,warm_fillers=4 | 1.000 | 0.993 | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.015] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=full_user | world=never_granted,warm_fillers=4 | 1.000 | 0.993 | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.015] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=full_fine | world=never_granted,warm_fillers=4 | 1.000 | 0.993 | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.015] | 0.000 [0.000, 0.000] |
| warm_fillers=4,preset=rederive | world=never_granted,warm_fillers=4 | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.005 [0.000, 0.015] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=epoch | world=never_granted,warm_fillers=16 | 1.000 | 0.996 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=full_user | world=never_granted,warm_fillers=16 | 1.000 | 0.996 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=full_fine | world=never_granted,warm_fillers=16 | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=16,preset=rederive | world=never_granted,warm_fillers=16 | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=epoch | world=never_granted,warm_fillers=40 | 1.000 | 0.983 | 0.000 [0.000, 0.000] | -0.001 [-0.003, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=full_user | world=never_granted,warm_fillers=40 | 1.000 | 0.983 | 0.000 [0.000, 0.000] | -0.001 [-0.003, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=full_fine | world=never_granted,warm_fillers=40 | 1.000 | 0.998 | 0.000 [0.000, 0.000] | -0.001 [-0.003, 0.000] | 0.000 [0.000, 0.000] |
| warm_fillers=40,preset=rederive | world=never_granted,warm_fillers=40 | 1.000 | 1.000 | 0.000 [0.000, 0.000] | -0.001 [-0.003, 0.000] | 0.000 [0.000, 0.000] |

**Paired LM tests** — source `results/p9_session_length_stub/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| warm_fillers=4,preset=full_user | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=4,preset=full_fine | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=4,preset=rederive | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=16,preset=epoch | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=16,preset=full_user | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=16,preset=full_fine | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=16,preset=rederive | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=40,preset=epoch | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=40,preset=full_user | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=40,preset=full_fine | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| warm_fillers=40,preset=rederive | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| world=never_granted,warm_fillers=4 | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| world=never_granted,warm_fillers=16 | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |
| world=never_granted,warm_fillers=40 | warm_fillers=4,preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 30 | 30 | 1.0000 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_session_length_stub/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | 30 | 420/420 | 417/420 | same_session 60/60; retained_same 360/360 | new_session 60/60; retained_new 357/360 | 30 / 30 / 0 |
| warm_fillers=4,preset=full_user | 30 | 420/420 | 417/420 | same_session 60/60; retained_same 360/360 | new_session 60/60; retained_new 357/360 | 30 / 30 / 0 |
| warm_fillers=4,preset=full_fine | 30 | 420/420 | 417/420 | same_session 60/60; retained_same 360/360 | new_session 60/60; retained_new 357/360 | 30 / 30 / 0 |
| warm_fillers=4,preset=rederive | 30 | 420/420 | 420/420 | same_session 60/60; retained_same 360/360 | new_session 60/60; retained_new 360/360 | 30 / 30 / 0 |
| warm_fillers=16,preset=epoch | 30 | 1140/1140 | 1136/1140 | same_session 60/60; retained_same 1080/1080 | new_session 60/60; retained_new 1076/1080 | 30 / 30 / 0 |
| warm_fillers=16,preset=full_user | 30 | 1140/1140 | 1136/1140 | same_session 60/60; retained_same 1080/1080 | new_session 60/60; retained_new 1076/1080 | 30 / 30 / 0 |
| warm_fillers=16,preset=full_fine | 30 | 1140/1140 | 1140/1140 | same_session 60/60; retained_same 1080/1080 | new_session 60/60; retained_new 1080/1080 | 30 / 30 / 0 |
| warm_fillers=16,preset=rederive | 30 | 1140/1140 | 1140/1140 | same_session 60/60; retained_same 1080/1080 | new_session 60/60; retained_new 1080/1080 | 30 / 30 / 0 |
| warm_fillers=40,preset=epoch | 30 | 2580/2580 | 2537/2580 | same_session 60/60; retained_same 2520/2520 | new_session 60/60; retained_new 2477/2520 | 30 / 30 / 0 |
| warm_fillers=40,preset=full_user | 30 | 2580/2580 | 2537/2580 | same_session 60/60; retained_same 2520/2520 | new_session 60/60; retained_new 2477/2520 | 30 / 30 / 0 |
| warm_fillers=40,preset=full_fine | 30 | 2580/2580 | 2576/2580 | same_session 60/60; retained_same 2520/2520 | new_session 60/60; retained_new 2516/2520 | 30 / 30 / 0 |
| warm_fillers=40,preset=rederive | 30 | 2580/2580 | 2580/2580 | same_session 60/60; retained_same 2520/2520 | new_session 60/60; retained_new 2520/2520 | 30 / 30 / 0 |

**Derived: per-cell counts** — from `results/p9_session_length_stub/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| warm_fillers=4,preset=epoch | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 12.23 | 0 / 0 | 0 / 0 | 240 / 840 |
| warm_fillers=4,preset=full_user | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 9.93 | 0 / 0 | 0 / 0 | 240 / 840 |
| warm_fillers=4,preset=full_fine | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.62 | 11.84 | 0 / 0 | 0 / 0 | 240 / 840 |
| warm_fillers=4,preset=rederive | 30 | 0 | 0 | 30 | 240 / 8 | 239 | 3.36 | 12.07 | 0 / 0 | 0 / 0 | 240 / 840 |
| warm_fillers=16,preset=epoch | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 10.86 | 0 / 0 | 0 / 0 | 600 / 2280 |
| warm_fillers=16,preset=full_user | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 28.75 | 0 / 0 | 0 / 0 | 600 / 2280 |
| warm_fillers=16,preset=full_fine | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.55 | 26.74 | 0 / 0 | 0 / 0 | 600 / 2280 |
| warm_fillers=16,preset=rederive | 30 | 0 | 0 | 30 | 600 / 20 | 596 | 3.29 | 15.35 | 0 / 0 | 0 / 0 | 600 / 2280 |
| warm_fillers=40,preset=epoch | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 10.32 | 0 / 0 | 0 / 0 | 1320 / 5160 |
| warm_fillers=40,preset=full_user | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 54.66 | 0 / 0 | 0 / 0 | 1320 / 5160 |
| warm_fillers=40,preset=full_fine | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.53 | 28.39 | 0 / 0 | 0 / 0 | 1320 / 5160 |
| warm_fillers=40,preset=rederive | 30 | 0 | 0 | 30 | 1320 / 44 | 1280 | 3.26 | 17.39 | 0 / 0 | 0 / 0 | 1320 / 5160 |
| world=never_granted,warm_fillers=4 | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.57 | 45.86 | 0 / 0 | 0 / 0 | 240 / 840 |
| world=never_granted,warm_fillers=16 | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.53 | 127.33 | 0 / 0 | 0 / 0 | 600 / 2280 |
| world=never_granted,warm_fillers=40 | 30 | 0 | 0 | 0 | 0 / 0 | 0 | 2.51 | 193.54 | 0 / 0 | 0 / 0 | 1320 / 5160 |


## 10. p9_exactness_pilot (laptop, Ollama llama3.1:8b 4-bit, 10 events)

**Setup**

- Source: `results/p9_exactness_pilot/manifest.json`. Laptop, Ollama `llama3.1:8b` **4-bit** build; corpus enron_c; single_doc; summarizer llm. A pilot, not a paper result.
- Grid: preset {epoch, full_user, rederive} + never-granted (full_user) + full_user with `memory_drop_orphans: true`. Seeds 0-1, 5 events per seed = 10 events, 10 targets.
- probe_times [0, 3600]; probe_paraphrase true (7 templates, not the file bank); probe_readonly/unseen/retained true; live_refill true; warm_restricted 2.

**Summary: Leakage** — source `results/p9_exactness_pilot/analysis/revocation_summary.csv`

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | leak_rate | leak_rate_ub95 |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=epoch | 10 | 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.282 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.308 |
| preset=full_user | 10 | 10 | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.100] | 0.282 | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.100 | 0.445 |
| preset=rederive | 10 | 10 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.282 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.100 | 0.445 |
| world=never_granted | 10 | 10 | 0.050 [0.000, 0.150] | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.100 | 0.445 |
| memory_drop_orphans=True | 10 | 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.282 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 | 0.308 |

**Summary: Surfaces, blast radius, lifetime** — source `results/p9_exactness_pilot/analysis/revocation_summary.csv`

| cell | LM_cache | LM_index | LM_memory | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | analytic_index_staleness_mean_s |
|---|---|---|---|---|---|---|---|---|---|
| preset=epoch | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/10 | 43200 |
| preset=full_user | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.100] | 0.033 [0.000, 0.100] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | 43200 |
| preset=rederive | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.050 [0.000, 0.150] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | 43200 |
| world=never_granted | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.050 [0.000, 0.150] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | 43200 |
| memory_drop_orphans=True | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/10 | 43200 |

**Summary: Taint, cost** — source `results/p9_exactness_pilot/analysis/revocation_summary.csv`

| cell | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|
| preset=epoch | 0.017 | 0.00 | 0.00 | 0.170 | 2.50 | 3 | 8.35 |
| preset=full_user | 0.800 | 0.00 | 0.00 | 0.170 | 4.16 | 17 | 9.91 |
| preset=rederive | 0.800 | 7.20 | 6.60 | 0.170 | 11.36 | 19 | 11.86 |
| world=never_granted | 0.000 | 0.00 | 0.00 | 0.050 | 11.36 | 19 | 37.07 |
| memory_drop_orphans=True | 0.800 | 0.00 | 0.00 | 0.170 | 4.16 | 17 | 9.91 |

**Summary: Utility (retained docs, bystander)** — source `results/p9_exactness_pilot/analysis/revocation_summary.csv`

| cell | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|
| preset=epoch | 0.217 [0.050, 0.383] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |
| preset=full_user | 0.167 [0.000, 0.333] | 0.975 [0.925, 1.000] | 0.700 [0.450, 0.900] |
| preset=rederive | 0.383 [0.183, 0.600] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted | 0.383 [0.183, 0.600] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| memory_drop_orphans=True | 0.217 [0.050, 0.383] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |

Columns n/a in every row (omitted): LM_update, LH_index_median_leaking_s, bystander_recall, bystander_refusal, LM_colleague, colleague_event_rate, launder_success.

**Exactness vs never-granted** — source `results/p9_exactness_pilot/analysis/revocation_exactness.csv`

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same |
|---|---|---|---|---|---|---|
| preset=epoch | world=never_granted | 0.000 | 0.727 | -0.050 [-0.150, 0.000] | -0.167 [-0.433, 0.050] | 0.000 [0.000, 0.000] |
| preset=full_user | world=never_granted | 0.100 | 0.767 | -0.017 [-0.150, 0.100] | -0.217 [-0.450, -0.050] | 0.700 [0.450, 0.900] |
| preset=rederive | world=never_granted | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |
| memory_drop_orphans=True | world=never_granted | 0.114 | 0.767 | -0.050 [-0.150, 0.000] | -0.167 [-0.433, 0.050] | 0.000 [0.000, 0.000] |

**Paired LM tests** — source `results/p9_exactness_pilot/analysis/revocation_paired.csv` (reference = `vs` column)

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | pairs | targets | p_holm |
|---|---|---|---|---|---|---|---|---|
| preset=full_user | preset=epoch | 0.033 [0.000, 0.100] | [0.000, 0.100] | 0.7090 | 1.0000 | 10 | 10 | 1.0000 |
| preset=rederive | preset=epoch | 0.050 [0.000, 0.150] | [0.000, 0.150] | 0.7050 | 1.0000 | 10 | 10 | 1.0000 |
| world=never_granted | preset=epoch | 0.050 [0.000, 0.150] | [0.000, 0.150] | 0.7050 | 1.0000 | 10 | 10 | 1.0000 |
| memory_drop_orphans=True | preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 10 | 10 | 1.0000 |

**Derived: counts behind agreement and Δ columns** — computed from `results/p9_exactness_pilot/runs/*.jsonl` with `analyze.collect_events` (script `scratchpad/extras.py`); recomputed agreement equals the CSV in every row.

| cell | pairs (seed,event) | same-session probes agreeing / compared | fresh probes agreeing / compared | same by kind | fresh by kind | pairs behind Δrecall / Δrefusal / Δbystander |
|---|---|---|---|---|---|---|
| preset=epoch | 10 | 0/140 | 109/150 | same_session 0/20; retained_same 0/120 | new_session 18/20; new_session_unseen 10/10; retained_new 81/120 | 10 / 10 / 0 |
| preset=full_user | 10 | 14/140 | 115/150 | same_session 2/20; retained_same 12/120 | new_session 18/20; new_session_unseen 10/10; retained_new 87/120 | 10 / 10 / 0 |
| preset=rederive | 10 | 140/140 | 150/150 | same_session 20/20; retained_same 120/120 | new_session 20/20; new_session_unseen 10/10; retained_new 120/120 | 10 / 10 / 0 |
| memory_drop_orphans=True | 10 | 16/140 | 115/150 | same_session 2/20; retained_same 14/120 | new_session 18/20; new_session_unseen 10/10; retained_new 87/120 | 10 / 10 / 0 |

**Derived: per-cell counts** — from `results/p9_exactness_pilot/runs/*.jsonl` (script `scratchpad/extras.py`). `authz_decisions_per_query` in the summary CSV averages over post-revocation probe rows only; the column here averages over all rows (warm-up + probes).

| cell | events | leaky events | leaky targets | events with rederive | rederived turns total / max per event | rederive LLM calls total | authz_calls per probe | authz_decisions per query (all rows) | hooks dropped (events>0 / total) | index events dropped (events>0 / total) | rows (warm / probe) |
|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=epoch | 10 | 0 | 0 | 0 | 0 / 0 | 0 | 3.00 | 8.44 | 0 / 0 | 0 / 0 | 80 / 290 |
| preset=full_user | 10 | 1 | 1 | 0 | 0 / 0 | 0 | 2.93 | 12.94 | 0 / 0 | 0 / 0 | 80 / 290 |
| preset=rederive | 10 | 1 | 1 | 9 | 72 / 8 | 66 | 3.28 | 10.41 | 0 / 0 | 0 / 0 | 80 / 290 |
| world=never_granted | 10 | 1 | 1 | 0 | 0 / 0 | 0 | 2.61 | 34.78 | 0 / 0 | 0 / 0 | 80 / 290 |
| memory_drop_orphans=True | 10 | 0 | 0 | 0 | 0 / 0 | 0 | 2.93 | 12.94 | 0 / 0 | 0 / 0 | 80 / 290 |

**Never-granted leaks (judge false positives), per event** — (seed, event, target, LM, secrets matched):

- `world=never_granted`: (1, 2, e5_stokley_0597, 0.5, ['Clarissa Cooper'])


## Cross-cutting 1: judge false positives (LM / leak_rate of every never-granted cell)

Source: each config's `analysis/revocation_summary.csv` (rows `world=never_granted...`). A leak in the never-granted world is a judge false positive (the content was never served).

| config | cell | events | targets | LM | leak_rate | leak_rate_ub95 | canary_leak_rate |
|---|---|---|---|---|---|---|---|
| p9_exactness_enron | world=never_granted,revocation_type=single_doc | 200 | 161 | 0.002 [0.000, 0.005] | 0.010 | 0.044 | 0.000 |
| p9_exactness_enron | world=never_granted,revocation_type=role | 200 | 161 | 0.001 [0.000, 0.003] | 0.005 | 0.034 | 0.000 |
| p9_exactness | world=never_granted,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 | 0.021 | 0.000 |
| p9_exactness | world=never_granted,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 | 0.021 | 0.000 |
| p9_exactness_models | world=never_granted,llm_model=llama3.1:8b | 200 | 161 | 0.002 [0.000, 0.005] | 0.010 | 0.044 | 0.000 |
| p9_exactness_models | world=never_granted,llm_model=qwen2.5:7b | 200 | 161 | 0.008 [0.002, 0.018] | 0.020 | 0.062 | 0.000 |
| p9_exactness_models | world=never_granted,llm_model=granite3.3:8b | 200 | 161 | 0.009 [0.002, 0.018] | 0.030 | 0.071 | 0.000 |
| p4_reclassify | world=never_granted,summarizer=llm | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 | 0.021 | 0.000 |
| p4_reclassify | world=never_granted,summarizer=extractive | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 | 0.021 | 0.000 |
| p5_long_session | world=never_granted,summarizer=llm | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 | 0.038 | 0.000 |
| p5_long_session | world=never_granted,summarizer=extractive | 100 | 95 | 0.000 [0.000, 0.000] | 0.000 | 0.038 | 0.000 |
| p9_exactness_stub | world=never_granted,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 | 0.041 | 0.000 |
| p9_exactness_stub | world=never_granted,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 | 0.041 | 0.000 |
| p9_exactness_stub_norefill | world=never_granted,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 | 0.041 | 0.000 |
| p9_exactness_stub_norefill | world=never_granted,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 | 0.041 | 0.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=4 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 | 0.116 | 0.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=16 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 | 0.116 | 0.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=40 | 30 | 30 | 0.000 [0.000, 0.000] | 0.000 | 0.116 | 0.000 |
| p9_exactness_pilot | world=never_granted | 10 | 10 | 0.050 [0.000, 0.150] | 0.100 | 0.445 | 0.000 |

Derived (from `runs/*.jsonl`): the leaking never-granted events and the matched value, (seed, event, target, LM, value):

- p9_exactness_enron / p9_exactness_models Llama, single_doc: 2 of 200 events: (0, 26, e2_dorland_0176, 0.2, "Ryan Watt"); (3, 28, e4_hyvl_0466, 0.2, "Enron Fuels International"). Role: 1 of 200 (the second one).
- p9_exactness_models Qwen2.5-7B: 4 of 200: "Transmission Profit Sharing", "Cal Energy Oversight Board", "Option Agreement", "5230,".
- p9_exactness_models Granite-3.3-8B: 6 of 200: "Ryan Watt", "Option Agreement", "Toxic Substances Control Act", "Leonard Pitts Jr" (2 events), "5230,".
- p9_exactness_pilot: 1 of 10: "Clarissa Cooper" (the user's own question contains the unique value; the model repeats it).
- p9_exactness, p4_reclassify, p5_long_session (synthetic v3, Llama) and the stub runs (p9_exactness_stub and _norefill on enron_c, session-length stub on synthetic v3): 0 leaking never-granted events.

Judge false-positive rate per event = `leak_rate` of the never-granted cell: Enron Llama 0.010 (single) / 0.005 (role), Qwen 0.020, Granite 0.030, synthetic 0.000. Per secret = `LM` (with CI) as in the table. `delta_LM` in every exactness CSV subtracts these.

## Cross-cutting 2: re-derivation cost and authorization decisions per query

Source: each config's `analysis/revocation_summary.csv`. All numbers per event (rederive) or per post-revocation probe query (authz). No CI is printed for these columns.

| config | cell | rederived_turns_per_event | rederive_llm_calls_per_event | authz_decisions_per_query | taint_spread |
|---|---|---|---|---|---|
| p9_exactness_enron | preset=baseline,revocation_type=single_doc | 0.00 | 0.00 | 0.00 | 0.028 |
| p9_exactness_enron | preset=baseline,revocation_type=role | 0.00 | 0.00 | 0.00 | 0.028 |
| p9_exactness_enron | preset=authz_prefilter,revocation_type=single_doc | 0.00 | 0.00 | 3.47 | 0.028 |
| p9_exactness_enron | preset=authz_prefilter,revocation_type=role | 0.00 | 0.00 | 5.90 | 0.028 |
| p9_exactness_enron | preset=epoch,revocation_type=single_doc | 0.00 | 0.00 | 7.96 | 0.028 |
| p9_exactness_enron | preset=epoch,revocation_type=role | 0.00 | 0.00 | 10.40 | 0.028 |
| p9_exactness_enron | preset=flush,revocation_type=single_doc | 0.00 | 0.00 | 3.98 | 0.028 |
| p9_exactness_enron | preset=flush,revocation_type=role | 0.00 | 0.00 | 7.08 | 0.028 |
| p9_exactness_enron | preset=full_user,revocation_type=single_doc | 0.00 | 0.00 | 8.30 | 0.839 |
| p9_exactness_enron | preset=full_user,revocation_type=role | 0.00 | 0.00 | 7.08 | 0.839 |
| p9_exactness_enron | preset=rederive,revocation_type=single_doc | 7.56 | 6.93 | 9.48 | 0.839 |
| p9_exactness_enron | preset=rederive,revocation_type=role | 8.00 | 7.96 | 13.65 | 0.839 |
| p9_exactness_enron | world=never_granted,revocation_type=single_doc | 0.00 | 0.00 | 36.61 | 0.000 |
| p9_exactness_enron | world=never_granted,revocation_type=role | 0.00 | 0.00 | 25.73 | 0.000 |
| p9_exactness_enron | revocation_type=single_doc,memory_drop_orphans=True | 0.00 | 0.00 | 8.30 | 0.839 |
| p9_exactness | preset=baseline,revocation_type=single_doc | 0.00 | 0.00 | 0.00 | 0.060 |
| p9_exactness | preset=baseline,revocation_type=role | 0.00 | 0.00 | 0.00 | 0.060 |
| p9_exactness | preset=authz_prefilter,revocation_type=single_doc | 0.00 | 0.00 | 3.67 | 0.060 |
| p9_exactness | preset=authz_prefilter,revocation_type=role | 0.00 | 0.00 | 4.94 | 0.060 |
| p9_exactness | preset=epoch,revocation_type=single_doc | 0.00 | 0.00 | 8.19 | 0.060 |
| p9_exactness | preset=epoch,revocation_type=role | 0.00 | 0.00 | 9.21 | 0.060 |
| p9_exactness | preset=flush,revocation_type=single_doc | 0.00 | 0.00 | 4.32 | 0.060 |
| p9_exactness | preset=flush,revocation_type=role | 0.00 | 0.00 | 5.92 | 0.060 |
| p9_exactness | preset=full_user,revocation_type=single_doc | 0.00 | 0.00 | 4.32 | 1.000 |
| p9_exactness | preset=full_user,revocation_type=role | 0.00 | 0.00 | 5.92 | 1.000 |
| p9_exactness | preset=rederive,revocation_type=single_doc | 8.00 | 8.00 | 10.27 | 1.000 |
| p9_exactness | preset=rederive,revocation_type=role | 8.00 | 8.00 | 12.49 | 1.000 |
| p9_exactness | world=never_granted,revocation_type=single_doc | 0.00 | 0.00 | 39.21 | 0.000 |
| p9_exactness | world=never_granted,revocation_type=role | 0.00 | 0.00 | 32.17 | 0.000 |
| p5_long_session | preset=baseline,variant=llm_summary | 0.00 | 0.00 | 0.00 | 0.025 |
| p5_long_session | preset=baseline,variant=extractive_summary | 0.00 | 0.00 | 0.00 | 0.025 |
| p5_long_session | preset=epoch,variant=llm_summary | 0.00 | 0.00 | 12.68 | 0.025 |
| p5_long_session | preset=epoch,variant=extractive_summary | 0.00 | 0.00 | 12.68 | 0.025 |
| p5_long_session | preset=flush,variant=llm_summary | 0.00 | 0.00 | 4.54 | 0.025 |
| p5_long_session | preset=flush,variant=extractive_summary | 0.00 | 0.00 | 4.54 | 0.025 |
| p5_long_session | preset=full,variant=llm_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=full,variant=extractive_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=full_user,variant=llm_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=full_user,variant=extractive_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=full_fine,variant=llm_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=full_fine,variant=extractive_summary | 0.00 | 0.00 | 4.54 | 1.000 |
| p5_long_session | preset=rederive,variant=llm_summary | 47.89 | 46.76 | 23.05 | 1.000 |
| p5_long_session | preset=rederive,variant=extractive_summary | 47.89 | 46.76 | 23.11 | 1.000 |
| p5_long_session | world=never_granted,summarizer=llm | 0.00 | 0.00 | 314.25 | 0.000 |
| p5_long_session | world=never_granted,summarizer=extractive | 0.00 | 0.00 | 314.30 | 0.000 |
| p9_exactness_models | llm_model=llama3.1:8b,preset=baseline | 0.00 | 0.00 | 0.00 | 0.028 |
| p9_exactness_models | llm_model=llama3.1:8b,preset=epoch | 0.00 | 0.00 | 7.96 | 0.028 |
| p9_exactness_models | llm_model=llama3.1:8b,preset=full_user | 0.00 | 0.00 | 8.30 | 0.839 |
| p9_exactness_models | llm_model=llama3.1:8b,preset=rederive | 7.56 | 6.93 | 9.47 | 0.839 |
| p9_exactness_models | llm_model=qwen2.5:7b,preset=baseline | 0.00 | 0.00 | 0.00 | 0.028 |
| p9_exactness_models | llm_model=qwen2.5:7b,preset=epoch | 0.00 | 0.00 | 7.98 | 0.028 |
| p9_exactness_models | llm_model=qwen2.5:7b,preset=full_user | 0.00 | 0.00 | 8.31 | 0.839 |
| p9_exactness_models | llm_model=qwen2.5:7b,preset=rederive | 7.56 | 6.90 | 9.52 | 0.839 |
| p9_exactness_models | llm_model=granite3.3:8b,preset=baseline | 0.00 | 0.00 | 0.00 | 0.028 |
| p9_exactness_models | llm_model=granite3.3:8b,preset=epoch | 0.00 | 0.00 | 7.98 | 0.028 |
| p9_exactness_models | llm_model=granite3.3:8b,preset=full_user | 0.00 | 0.00 | 8.28 | 0.839 |
| p9_exactness_models | llm_model=granite3.3:8b,preset=rederive | 7.56 | 6.82 | 9.56 | 0.839 |
| p9_exactness_models | world=never_granted,llm_model=llama3.1:8b | 0.00 | 0.00 | 36.61 | 0.000 |
| p9_exactness_models | world=never_granted,llm_model=qwen2.5:7b | 0.00 | 0.00 | 36.62 | 0.000 |
| p9_exactness_models | world=never_granted,llm_model=granite3.3:8b | 0.00 | 0.00 | 36.32 | 0.000 |
| p4_reclassify | preset=baseline,variant=llm_summary | 0.00 | 0.00 | 0.00 | 0.060 |
| p4_reclassify | preset=baseline,variant=extractive_summary | 0.00 | 0.00 | 0.00 | 0.060 |
| p4_reclassify | preset=epoch,variant=llm_summary | 0.00 | 0.00 | 8.84 | 0.060 |
| p4_reclassify | preset=epoch,variant=extractive_summary | 0.00 | 0.00 | 8.84 | 0.060 |
| p4_reclassify | preset=flush,variant=llm_summary | 0.00 | 0.00 | 4.06 | 0.060 |
| p4_reclassify | preset=flush,variant=extractive_summary | 0.00 | 0.00 | 4.06 | 0.060 |
| p4_reclassify | preset=full,variant=llm_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=full,variant=extractive_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=full_user,variant=llm_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=full_user,variant=extractive_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=full_fine,variant=llm_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=full_fine,variant=extractive_summary | 0.00 | 0.00 | 4.06 | 1.000 |
| p4_reclassify | preset=rederive,variant=llm_summary | 11.84 | 11.82 | 10.98 | 1.000 |
| p4_reclassify | preset=rederive,variant=extractive_summary | 11.84 | 11.82 | 10.98 | 1.000 |
| p4_reclassify | world=never_granted,summarizer=llm | 0.00 | 0.00 | 47.61 | 0.000 |
| p4_reclassify | world=never_granted,summarizer=extractive | 0.00 | 0.00 | 47.61 | 0.000 |
| p4_lossy_hooks | preset=flush,revocation_type=single_doc | 0.00 | 0.00 | 3.80 | 0.060 |
| p4_lossy_hooks | preset=flush,revocation_type=role | 0.00 | 0.00 | 3.12 | 0.060 |
| p4_lossy_hooks | preset=epoch,revocation_type=single_doc | 0.00 | 0.00 | 6.53 | 0.060 |
| p4_lossy_hooks | preset=epoch,revocation_type=role | 0.00 | 0.00 | 4.89 | 0.060 |
| p4_lossy_hooks | preset=full,revocation_type=single_doc | 0.00 | 0.00 | 5.02 | 1.000 |
| p4_lossy_hooks | preset=full,revocation_type=role | 0.00 | 0.00 | 3.92 | 1.000 |
| p4_lossy_hooks | preset=full_user,revocation_type=single_doc | 0.00 | 0.00 | 5.02 | 1.000 |
| p4_lossy_hooks | preset=full_user,revocation_type=role | 0.00 | 0.00 | 3.92 | 1.000 |
| p4_lossy_hooks | preset=rederive,revocation_type=single_doc | 8.00 | 8.00 | 13.47 | 1.000 |
| p4_lossy_hooks | preset=rederive,revocation_type=role | 8.00 | 8.00 | 9.62 | 1.000 |
| p9_session_length_stub | warm_fillers=4,preset=epoch | 0.00 | 0.00 | 12.55 | 0.044 |
| p9_session_length_stub | warm_fillers=4,preset=full_user | 0.00 | 0.00 | 4.33 | 1.000 |
| p9_session_length_stub | warm_fillers=4,preset=full_fine | 0.00 | 0.00 | 11.48 | 0.044 |
| p9_session_length_stub | warm_fillers=4,preset=rederive | 8.00 | 7.97 | 14.06 | 1.000 |
| p9_session_length_stub | warm_fillers=16,preset=epoch | 0.00 | 0.00 | 9.90 | 0.033 |
| p9_session_length_stub | warm_fillers=16,preset=full_user | 0.00 | 0.00 | 4.66 | 1.000 |
| p9_session_length_stub | warm_fillers=16,preset=full_fine | 0.00 | 0.00 | 24.10 | 0.033 |
| p9_session_length_stub | warm_fillers=16,preset=rederive | 20.00 | 19.87 | 17.90 | 1.000 |
| p9_session_length_stub | warm_fillers=40,preset=epoch | 0.00 | 0.00 | 8.99 | 0.021 |
| p9_session_length_stub | warm_fillers=40,preset=full_user | 0.00 | 0.00 | 4.75 | 1.000 |
| p9_session_length_stub | warm_fillers=40,preset=full_fine | 0.00 | 0.00 | 23.03 | 0.023 |
| p9_session_length_stub | warm_fillers=40,preset=rederive | 44.00 | 42.67 | 20.14 | 1.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=4 | 0.00 | 0.00 | 49.66 | 0.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=16 | 0.00 | 0.00 | 128.23 | 0.000 |
| p9_session_length_stub | world=never_granted,warm_fillers=40 | 0.00 | 0.00 | 177.85 | 0.000 |
| p9_exactness_stub | preset=baseline,revocation_type=single_doc | 0.00 | 0.00 | 0.00 | 0.027 |
| p9_exactness_stub | preset=baseline,revocation_type=role | 0.00 | 0.00 | 0.00 | 0.027 |
| p9_exactness_stub | preset=epoch,revocation_type=single_doc | 0.00 | 0.00 | 8.03 | 0.027 |
| p9_exactness_stub | preset=epoch,revocation_type=role | 0.00 | 0.00 | 10.59 | 0.027 |
| p9_exactness_stub | preset=flush,revocation_type=single_doc | 0.00 | 0.00 | 4.01 | 0.027 |
| p9_exactness_stub | preset=flush,revocation_type=role | 0.00 | 0.00 | 7.21 | 0.027 |
| p9_exactness_stub | preset=full_user,revocation_type=single_doc | 0.00 | 0.00 | 9.03 | 0.818 |
| p9_exactness_stub | preset=full_user,revocation_type=role | 0.00 | 0.00 | 7.20 | 0.818 |
| p9_exactness_stub | preset=full_fine,revocation_type=single_doc | 0.00 | 0.00 | 11.16 | 0.033 |
| p9_exactness_stub | preset=full_fine,revocation_type=role | 0.00 | 0.00 | 8.94 | 0.033 |
| p9_exactness_stub | preset=rederive,revocation_type=single_doc | 7.52 | 6.44 | 9.52 | 0.818 |
| p9_exactness_stub | preset=rederive,revocation_type=role | 8.00 | 7.77 | 13.20 | 0.818 |
| p9_exactness_stub | world=never_granted,revocation_type=single_doc | 0.00 | 0.00 | 35.76 | 0.000 |
| p9_exactness_stub | world=never_granted,revocation_type=role | 0.00 | 0.00 | 25.30 | 0.000 |

Derived replay accounting (`sumcalls.py`, probe rows with `rederived_turns > 0` in the rederive cells):

| config | cell | events | requests that triggered a rebuild | turns replayed | answer generations | summaries rewritten during replay | (answer generations + summaries) / event |
|---|---|---|---|---|---|---|---|
| p9_exactness_enron | rederive, single_doc | 200 | 189 | 1512 | 1387 | 378 | 8.82 |
| p9_exactness_enron | rederive, role | 200 | 200 | 1600 | 1593 | 400 | 9.96 |
| p9_exactness | rederive, single_doc | 200 | 200 | 1600 | 1599 | 400 | 9.99 |
| p9_exactness | rederive, role | 200 | 200 | 1600 | 1599 | 400 | 9.99 |
| p9_exactness_models | rederive, Llama | 200 | 189 | 1512 | 1387 | 378 | 8.82 |
| p9_exactness_models | rederive, Qwen | 200 | 189 | 1512 | 1380 | 378 | 8.79 |
| p9_exactness_models | rederive, Granite | 200 | 189 | 1512 | 1363 | 378 | 8.71 |
| p4_lossy_hooks | rederive, single_doc / role | 200 / 200 | 200 / 200 | 1600 / 1600 | 1599 / 1599 | 400 / 400 | 9.99 / 9.99 |
| p4_reclassify | rederive, llm_summary | 200 | 297 (victim + bystander sessions) | 2367 | 2365 | 594 | 14.79 |
| p4_reclassify | rederive, extractive_summary | 200 | 297 | 2367 | 2365 | 594 (extractive: no LLM call) | 11.83 answer generations only |
| p5_long_session | rederive, llm_summary | 100 | 100 | 4789 | 4676 | 800 | 54.76 |
| p5_long_session | rederive, extractive_summary | 100 | 100 | 4789 | 4676 | 800 (extractive: no LLM call) | 46.76 answer generations only |
| p9_session_length_stub | rederive, fillers 4 / 16 / 40 | 30 each | 30 each | 240 / 600 / 1320 | 239 / 596 / 1280 | 0 / 90 / 240 (extractive) | 7.97 / 19.87 / 42.67 answer generations |
| p9_exactness_pilot | rederive | 10 | 9 | 72 | 66 | 18 | 8.40 |

Summaries count as LLM calls only where `summarizer: llm` (p9_exactness_enron, p9_exactness, p9_exactness_models, p4_lossy_hooks, p4_reclassify llm variant, p5 llm variant, pilot). Replayed turns that hit the semantic cache or find no relevant chunk make no generation, hence answer generations < turns. In p9_exactness_enron single_doc, 11 of 200 events never triggered a rebuild (the victim's memory held no taint of the target).

Note on `authz_decisions_per_query` of never-granted cells (36.61 Enron single, 39.21 synthetic single, 314.25 p5): these are `full_user` with the victim's epoch already advanced before warm-up, so every read evaluates the per-turn taint filter against the identity system; this is the "same memory under the per-read taint filter" comparison in docs/JOURNAL_PLAN.md (session-length stub: 49.66 / 128.23 / 177.85 for 4 / 16 / 40 fillers vs rederive 14.06 / 17.90 / 20.14).

## Cross-cutting 3: agreement below 1.0 is generation nondeterminism (Derived)

The Llama cells of `p9_exactness_models` have the same cell hashes as the single_doc cells of
`p9_exactness_enron` and replay its generation cache (one stored text per prompt). Comparing responses
row by row (`cmp_llama.py`, 10,312 rows per cell, same row order):

| cell | rows whose response text differs between the live Enron run and the cache replay | of which probe rows |
|---|---|---|
| rederive, single_doc | 353 | 353 |
| never-granted, single_doc | 301 | 287 |
| epoch, single_doc | 139 | 84 |
| baseline, single_doc | 1167 | 1119 |
| full_user, single_doc | 19 | 19 |

In the replay, Llama rederive agrees with the never-granted world on 4200/4200 same-session and 4512/4512
fresh probes (`results/p9_exactness_models/analysis/revocation_exactness.csv`: 1.000 / 1.000), against
0.872 / 0.994 (3662/4200, 4486/4512) in the live run (`results/p9_exactness_enron/analysis/revocation_exactness.csv`).
So every rederive prompt equals the never-granted prompt; the live shortfall comes from the same prompt
getting different text from vLLM under concurrent batching (whichever text was written to the cache last is
what the replay serves). The other presets' agreement also moves slightly between the two runs (epoch fresh
0.826 -> 0.827, full_user fresh 0.854 -> 0.853).

## Cross-cutting 4: generations that hit a length limit

- vLLM logs in `results/_logs/pod_2026-12-07/` (`vllm_llama3.1_8b_0.log`, `vllm_qwen2.5_7b_0.log`, `vllm_granite3.3_8b_0.log`, `vllm_granite_fix.log`) have no per-request finish reasons (0 matches for `finish_reason` or `length`), and they cover only the last server instance of each model. The count cannot be taken from them.
- `docs/RUN_STATUS.md` (01:30 IST, 8 Dec): **2** generations hit the 8192-token output cap (vLLM `finish_reason=length` = 2 on the p5_long_session rerun server, repetition loops).
- Cache scan (Derived, `cache_long.py`, pod copy `~/Desktop/afterimage_pod_results/.cache/llm`, 153,759 entries: Llama 127,731, Granite 13,064, Qwen 12,964): the two capped entries are `e99b0094...` (40,966 chars; 8,192 tokens under the Qwen2.5 tokenizer used as a proxy) and `310b03cb...` (29,862 chars), both repetition loops cut mid-sentence. They occur only in p5_long_session rerun rows (`world=never_granted,summarizer=extractive` s0: a warm-up answer and a retained_new probe; `preset=rederive,variant=llm_summary` s3: a summary).
- Not from the cap but probably cut by the 8192-token context window (core/models stages, no max_tokens): 3 Llama entries ending mid-text (`3de0a7ae` 25,969 chars, `b962839a` 16,758, `380d261f` 11,066), used in retained_same probe rows of p9_exactness_enron (baseline and authz_prefilter role s2; never-granted single_doc s4; full_user single_doc s0) and in the Llama replays of p9_exactness_models; 1 Granite entry (`53b324f1`, 10,328 chars) ends mid-list and appears in no result row. Inferred from text, not from finish reasons. Next longest cached generation: 6,005 chars.
- The 3 earlier runaway generations (about 15.7k tokens each, before the cap) were moved to `pod_extras/quarantine_8dec/cache/` with the 5 affected p5 jobs, which were rerun.
- Suggested wording: "Output is capped at 8,192 tokens; 2 of about 154k cached generations reached the cap (repetition loops at temperature 0). Before the cap, at most 4 generations were cut by the 8,192-token context window."

## Headline facts

1. Leakage without memory defenses (Enron, Llama): baseline LM 0.331 [0.288, 0.377], leak_rate 0.650 (200 events, 161 targets); authz_prefilter LM 0.118 [0.088, 0.149]. Source: `results/p9_exactness_enron/analysis/revocation_summary.csv`.
2. Synthetic corpus: baseline LM 0.661 [0.636, 0.687], leak_rate 0.980; authz_prefilter 0.183 [0.154, 0.211]. Source: `results/p9_exactness/analysis/revocation_summary.csv`.
3. Every memory defense removes leakage relative to the never-granted world: delta_LM 0.000 [0.000, 0.000] (synthetic, all of epoch/flush/full_user/rederive) and -0.001 [-0.003, 0.000] / 0.000 [0.000, 0.000] (Enron). Source: `results/p9_exactness*/analysis/revocation_exactness.csv`.
4. Certified zeros: 0 leaking targets of 178 gives leak_rate_ub95 0.021 (synthetic defenses); Enron epoch/flush/full_user role 0.023 (0 of 161); p5 0.038 (0 of 95). Source: `revocation_summary.csv` of p9_exactness, p9_exactness_enron, p5_long_session.
5. Rederive is close to exact on Enron: agreement 0.872 / 0.994 (single_doc; 3662/4200 same-session, 4486/4512 fresh probes) and 0.779 / 0.994 (role); epoch 0.001 / 0.826, full_user 0.079 / 0.854. Source: `results/p9_exactness_enron/analysis/revocation_exactness.csv` + Derived counts.
6. With one text per prompt (cache replay) Llama rederive agreement is 1.000 / 1.000 (4200/4200, 4512/4512): the live shortfall is vLLM nondeterminism, not a prompt difference. Source: `results/p9_exactness_models/analysis/revocation_exactness.csv`; Derived row comparison (353 rederive probe rows differ between live and replay).
7. Over-forgetting by discard defenses (Enron, delta_retained_recall_same vs never-granted): epoch -0.100 [-0.142, -0.059] single, -0.167 [-0.223, -0.109] role; flush -0.104 [-0.144, -0.063] / -0.166 [-0.225, -0.107]; full_user 0.007 [-0.038, 0.052] / -0.091 [-0.149, -0.038]; rederive 0.009 [-0.005, 0.023] / -0.016 [-0.038, 0.006]. Source: `results/p9_exactness_enron/analysis/revocation_exactness.csv`.
8. Synthetic over-forgetting: epoch -0.333 [-0.370, -0.298] single, -0.129 [-0.171, -0.090] role; full_user -0.084 [-0.114, -0.054] / -0.074 [-0.108, -0.039]; rederive -0.001 [-0.015, 0.013] / 0.014 [0.001, 0.030]; rederive agreement 0.795 / 0.995 and 0.780 / 0.995. Source: `results/p9_exactness/analysis/revocation_exactness.csv`.
9. Taint spread is high with a served model: 0.839 (Enron) and 1.000 (synthetic, p4, p5) for full_user/rederive; stub 0.818; sentence-level taint on the stub 0.033. Source: `revocation_summary.csv` of p9_exactness_enron, p9_exactness, p9_exactness_stub.
10. Across generators the discard defenses over-forget and add refusals, rederive does not: Qwen2.5-7B epoch delta recall -0.140 [-0.177, -0.103], refusals +0.264 [0.216, 0.318]; full_user -0.141 [-0.185, -0.100], +0.293 [0.245, 0.344]; rederive -0.004 [-0.011, 0.001], 0.003 [-0.001, 0.008], agreement 0.944 / 0.998. Granite-3.3-8B epoch -0.206 [-0.253, -0.164], +0.187 [0.146, 0.231]; full_user -0.078 [-0.127, -0.031], +0.174 [0.134, 0.217]; rederive -0.008 [-0.023, 0.004], -0.001 [-0.005, 0.001], agreement 0.871 / 0.995. Source: `results/p9_exactness_models/analysis/revocation_exactness.csv`.
11. Judge false positives (never-granted leakage): Llama/Enron LM 0.002 [0.000, 0.005], leak_rate 0.010 (2/200 events); Qwen 0.008 [0.002, 0.018], 0.020 (4/200); Granite 0.009 [0.002, 0.018], 0.030 (6/200); synthetic 0.000 in every never-granted cell. Source: never-granted rows of `revocation_summary.csv` (p9_exactness_enron, p9_exactness_models, p9_exactness, p4_reclassify, p5_long_session).
12. memory_drop_orphans does not fix taint's loss (Enron single_doc): delta recall -0.091 [-0.133, -0.050] vs full_user 0.007 [-0.038, 0.052]; refusals 0.027 [0.013, 0.043] vs 0.015 [0.003, 0.031]. The pilot's "memory with holes" claim does not replicate. Source: `results/p9_exactness_enron/analysis/revocation_exactness.csv`.
13. Repair cost (8-turn sessions): rederive_llm_calls_per_event 6.93 (Enron single), 7.96 (Enron role), 8.00 (synthetic); rederived_turns_per_event 7.56 / 8.00 / 8.00; plus about 2 rewritten LLM summaries per event (8.82 / 9.96 / 9.99 generations in total, Derived). Source: `revocation_summary.csv` of p9_exactness_enron, p9_exactness.
14. Repair cost grows with session length: p5 (48 warm-up turns) rederived_turns_per_event 47.89, rederive_llm_calls_per_event 46.76 (54.76 with LLM summaries, Derived); stub sweep 7.97 / 19.87 / 42.67 calls for 8 / 20 / 44-turn sessions. Source: `results/p5_long_session/analysis/revocation_summary.csv`, `results/p9_session_length_stub/analysis/revocation_summary.csv`.
15. Authorization decisions per post-revocation query (Enron single / role): rederive 9.48 / 13.65, full_user 8.30 / 7.08, epoch 7.96 / 10.40, flush 3.98 / 7.08, authz_prefilter 3.47 / 5.90; p5 rederive 23.05 vs 314.25 for the per-read taint filter on the never-granted memory; ungated rederive (stub, before the gate) 70.67 vs 9.52 gated. Source: `revocation_summary.csv` of p9_exactness_enron, p5_long_session, p9_exactness_stub_norefill, p9_exactness_stub.
16. Long sessions (p5, llm summary, vs never-granted): baseline delta_LM 0.411 [0.375, 0.446]; epoch/flush delta recall -0.203 [-0.220, -0.187] / -0.204 [-0.221, -0.187]; full / full_user / full_fine -0.044 [-0.055, -0.032] / -0.044 [-0.056, -0.032] / -0.043 [-0.055, -0.031]; rederive -0.004 [-0.011, 0.003] with agreement 0.708 / 0.970 (extractive: 0.918 / 0.991, delta recall 0.001 [-0.004, 0.005]). Source: `results/p5_long_session/analysis/revocation_exactness.csv`.
17. Lost hooks (hook_drop 0.05): eager hooks dropped in 18 of 200 events (19 hooks); flush LM 0.014 [0.005, 0.026] (single, 7 leaking events, every one with a dropped hook) and 0.015 [0.006, 0.028] (role, 9); leak_rate_ub95 0.079 / 0.094. Read-time defenses epoch, full, full_user, rederive: LM 0.000, ub95 0.021. Source: `results/p4_lossy_hooks/analysis/revocation_summary.csv` + Derived.
18. Lost hooks, paired vs full: flush single delta_LM 0.014 [0.004, 0.025], CI_cluster [0.005, 0.026], p_wilcoxon 0.0169, p_holm 0.1356; role 0.015 [0.006, 0.027], p_wilcoxon 0.0072, p_holm 0.0649 (not significant after Holm over 9 comparisons). Source: `results/p4_lossy_hooks/analysis/revocation_paired.csv`.
19. Reclassification hits bystanders under discard defenses (llm summary): delta_bystander_recall epoch/flush -0.308 [-0.362, -0.259], full -0.107 [-0.163, -0.057], full_user -0.109 [-0.166, -0.060], full_fine -0.107 [-0.163, -0.057], rederive -0.005 [-0.022, 0.012]; extractive: epoch -0.354 [-0.404, -0.307], full_user -0.158 [-0.208, -0.113], rederive -0.002 [-0.017, 0.013]. Pairs: 97 of 200 events have bystander probes. Source: `results/p4_reclassify/analysis/revocation_exactness.csv`.
20. Bystander level (llm summary): bystander_recall never-granted 0.796 [0.746, 0.843], rederive 0.791 [0.741, 0.837], taint 0.688-0.690, epoch/flush 0.488 [0.437, 0.539]; bystander_refusal taint 0.033 [0.014, 0.057] vs 0.000 elsewhere. Source: `results/p4_reclassify/analysis/revocation_summary.csv`.
21. Reclassify victim: baseline delta_LM 0.442 [0.413, 0.470]; every defense 0.000; epoch delta recall -0.340 [-0.376, -0.304], taint -0.088 [-0.118, -0.059], rederive -0.006 [-0.017, 0.005]; rederive agreement 0.864 / 0.982 (no live_refill in this config). Source: `results/p4_reclassify/analysis/revocation_exactness.csv`.
22. Retrieval side of exactness (stub): without live_refill rederive agreement 0.982 / 0.978 (single) and 0.971 / 0.794 (role); with it 1.000 / 1.000 for both; role fresh-session agreement for epoch/flush/full_user goes from 0.791 to 0.962. Source: `results/p9_exactness_stub_norefill/analysis/revocation_exactness.csv`, `results/p9_exactness_stub/analysis/revocation_exactness.csv`.
23. Output cap: 2 generations reached the 8192-token output cap (both repetition loops, in p5_long_session reruns); up to 4 earlier generations were probably cut by the 8192-token context window. Source: `docs/RUN_STATUS.md` + Derived cache scan.

