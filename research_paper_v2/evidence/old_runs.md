# Evidence ledger: old-draft numbers (Enron existence, real-stack check, synthetic track, Guard)

Built 8 Dec 2026 by checking every number in the previous draft (`old_paper.txt`, Sections VIII-C, VIII-D/E stub
rows, VIII-F and IX; Tables 7, 8 (stub rows), 9-14; Figs. 3-4) against files on this machine. Nothing in
`results/`, `results-calc/` or configs was changed.

## How the check was done

- **Two copies.** `results-calc/results/` and `results/` hold the same `manifest.json` and `analysis/summary.md`
  for every folder present in both; the only difference is CRLF line endings in `results-calc`
  (`diff --strip-trailing-cr` is empty). `results-calc` additionally holds the raw runs of `enron_existence`,
  `enron_revocation` (complete), `model_grid_8b` and `rq3_existence_8b`, which `results/` lacks or holds only
  partially. `~/Downloads/result/` and `~/Downloads/results-calc/` are byte copies of the same folders.
- **Stored `analysis/` folders are pre-audit** (8-14 Oct 2026, judge mode `source`). The old draft says its
  synthetic-track numbers come from re-analysing the logs with the post-audit judge (mode `unique`). Because
  `analyze.py` has no output-directory option, I re-analysed each run in a scratch copy
  (`/private/tmp/claude-501/s/518957427099/scratchpad/an/<name>/`: copied `manifest.json`, `runs/` symlinked
  read-only to the original) with the current `analyze.py` (default judge `unique`). Paired references are
  given per table below. "File value" = that re-analysis unless a stored file is named.
- **Raw logs missing on this machine** for the final (`warm_restricted: 2`) versions of `rq1_surfaces`,
  `rq_baselines_revocation`, `rq4_ablation_revocation`, `rq5_collateral`, `model_grid_7b`: `results/<name>/runs/`
  holds only a restart from 8 Oct 16:04-19:12 that stopped after 1-7 files (inventory below). The
  laundering run (`rq6_taint_stress`, Llama), `rq5_overhead`, `rq5_collateral_8b`, the 5-seed `rq3_existence_8b`
  and the min-grid stub runs (`p_min_existence_stub`, `p_min_defenses_stub`, `p_min_update_stub`) are not on this
  machine at all (searched `/`, excluding `Library`). `results/_superseded/rq1_surfaces_v1`,
  `rq1_surfaces_target_only` and `rq4_ablation_revocation_v1` are complete earlier runs of the same grids without
  `warm_restricted`; they reproduce the target-document numbers exactly (see Tables 9 and ablation).
- Status: **confirmed** = same value to the printed precision; **differs** = a file exists for the same run but
  gives another value (new value shown); **not found** = no file on this machine holds the number;
  **partial** = only part of the run is present.

### Raw-run inventory (complete = all seeds of all cells)

| Folder | Cells x seeds in manifest | Present | Used for |
|---|---|---|---|
| `results/rq1_surfaces` (warm_restricted 2) | 12 x 5 | 6 files, 1 partial (2 cells) | Table 9 blast radius: **missing** |
| `results/_superseded/rq1_surfaces_v1` (no warm_restricted) | 12 x 5 | complete | Table 9 target columns |
| `results/_superseded/rq1_surfaces_target_only` | 12 x 5 | complete (no LM_all_lost probes) | Table 9 target columns |
| `results/rq2_revocation_window` | 12 x 5 | complete | Table 10, Fig. 3(a) |
| `results/rq2_cache_sweep` | 12 x 5 | complete | Fig. 3(b) |
| `results/rq3_existence` | 4 x 5 | complete | Table 11 stub row |
| `results/rq3_existence_local` (Qwen2.5-3B) | 3 x 3 | complete | Table 11 Qwen row |
| `results-calc/results/rq3_existence_8b` (Llama) | 3 x **3** seeds | complete for 3 seeds | Table 11 Llama row (draft used 5 seeds) |
| `results/rq_baselines_revocation` | 8 x 5 | baseline/single_doc 5 seeds; baseline/offboard 1 seed + partial; rest 0 | Table 12 row 1 only |
| `results/rq4_ablation_revocation` (probe_times incl. 64,800 s) | 8 x 5 | `none` 5 seeds, `acl_prefilter` 3 + partial, rest 0 | not usable |
| `results/_superseded/rq4_ablation_revocation_v1` | 8 x 5 | complete | ablation paragraph |
| `results/rq4_ablation_existence` | 40 x 5 | complete | not cited in the old draft |
| `results/rq5_collateral` | 8 x 5 | 1 seed of baseline/single_doc + partial | Table 13: **missing** |
| `results/rq5_leakage` | 4 x 5 | complete | legacy vs baseline_shared |
| `results/rq5_utility` | 4 x 5 | complete | utility paragraph |
| `results/model_grid_local` (Qwen2.5-3B) | 4 x 5 | complete | Table 14 |
| `results-calc/results/model_grid_8b` (Llama-3.1-8B) | 4 x 5 | complete | Table 14 |
| `results/model_grid_7b` (Qwen2.5-7B) | 4 x 5 | stub/baseline only + partial | none (draft says no results) |
| `results-calc/results/enron_existence` | 3 x **1** seed (strawman, baseline, full) | complete | **not** the Table 7 run |
| `results-calc/results/enron_revocation` | 4 x 5 | complete | not cited (older Enron stub run) |
| `results/real_stack_demo/demo.json`, `demo_qwen2.5-7b.json` | 10 targets each | complete | Section VIII-F(b) |
| `results/guard/latency.json`, `overhead.json`, `leak_10.json` | - | complete | Guard |

## Setup facts per run (from `manifest.json`)

All synthetic runs: corpus `data/corpus.jsonl` (v2, 5 tenants x 100 docs, generator seed 20261006; no `corpus`
key in the manifest means this corpus), embedder `all-MiniLM-L6-v2`, reranker
`cross-encoder/ms-marco-MiniLM-L-6-v2`. Events are per seed; seeds are listed in the manifest. Default probe
schedule (`experiments.DEFAULT_PROBE_TIMES`, current code) is 0, 60, 600, 1800, 3600, 7200, 14400, 28800,
43200, 86400, 129600, 172800 s; runs that override it are noted. Pre-audit presets: `baseline` in these
manifests is the tenant-shared cache (reported as `baseline_shared` in the old draft).

| Run | Experiment | Generator | Grid | Seeds | Events or targets | Sync / other | Probe times |
|---|---|---|---|---|---|---|---|
| `_superseded/rq1_surfaces_v1` | revocation | stub | open_surface {none,index,cache,memory} x revocation_type {single_doc,role,user_offboard}, preset full | 0-4 | 50/seed = 250/cell | periodic:86400; no warm_restricted | default |
| `rq1_surfaces` (final, incomplete) | same | stub | same | 0-4 | 50/seed | periodic:86400, warm_restricted 2 | default |
| `rq2_revocation_window` | revocation | stub | sync {periodic:3600, periodic:86400, event:0.0, event:0.05:86400} x cache_ttl_s {600,3600,86400}, preset baseline (shared) | 0-4 | 40/seed = 200/cell | - | 0, 60, 300, 900, 1800, 3600, 7200, 14400, 21600, 43200, 64800, 86400, 129600, 172800 |
| `rq2_cache_sweep` | revocation | stub | cache_threshold {0.80,0.85,0.90,0.95} x cache_ttl_s {600,3600,21600}, preset baseline (shared) | 0-4 | 40/seed = 200/cell | live ACLs, summary_after 0, probe_paraphrase true | default |
| `rq3_existence` | existence | stub | preset {strawman, baseline, legacy, full} | 0-4 | all targets; 2400 test probes/attacker | live, with_reranker, insider+outsider, victim_warmup 0.5 | - |
| `rq3_existence_local` | existence | ollama qwen2.5:3b | preset {strawman, baseline, full} | 0-2 | 8 targets/tenant; 384 test probes/attacker | same | - |
| `results-calc/rq3_existence_8b` | existence | ollama llama3.1:8b | preset {strawman, baseline, full} | 0-2 | 8 targets/tenant; 384 test probes/attacker | same | - |
| `rq_baselines_revocation` | revocation | stub | preset {baseline, authz_prefilter, authz_postfilter, full} x {single_doc, user_offboard} | 0-4 | 50/seed | periodic:86400, warm_restricted 2 | default |
| `_superseded/rq4_ablation_revocation_v1` | revocation | stub | ablate {none + 7 switches}, preset full | 0-4 | 40/seed = 200/cell | event:0.05:86400 | default (no 64,800 s probe) |
| `rq4_ablation_revocation` (final, incomplete) | same | stub | same | 0-4 | 40/seed | event:0.05:86400 | rq2 schedule (incl. 64,800 s) |
| `rq5_collateral` (incomplete) | revocation | stub | revocation_type {single_doc, role} x variant {baseline, legacy, full, full_no_transitive_taint} | 0-4 | 40/seed | periodic:86400, warm_restricted 2, probe_retained | default |
| `rq5_leakage` | revocation | stub | preset {strawman, baseline, legacy, full} | 0-4 | 50/seed = 250/cell | periodic:86400 | default |
| `rq5_utility` | utility | stub | preset {strawman, baseline, legacy, full} | 0-4 | 300 queries/seed = 3000/cell | - | - |
| `model_grid_local` | revocation | stub vs ollama qwen2.5:3b | llm_backend x preset {baseline, full} | 0-4 | 20/seed = 100/cell (81 targets) | periodic:86400 | default |
| `results-calc/model_grid_8b` | revocation | stub vs ollama llama3.1:8b | same | 0-4 | 20/seed = 100/cell (81 targets) | periodic:86400 | default |
| `results-calc/enron_existence` | existence | stub | preset {strawman, baseline, full} | 0 only | 20 targets/tenant; 320 test probes/attacker | corpus `enron`, live, with_reranker | - |
| `results-calc/enron_revocation` | revocation | stub | preset {baseline, full} x {single_doc, role} | 0-4 | 30/seed (118 scorable events/cell) | corpus `enron`, periodic:86400, warm_restricted 2 | default |
| `real_stack_demo/demo.json` | script `scripts/real_stack_demo.py` | ollama llama3.1:8b (judge qwen2.5:7b, script default) | 10 targets, tenant e1, seed 0 | - | 10 | corpus `enron_c`; LangChain create_agent + SummarizationMiddleware, Chroma (live ACL filter), RedisVL SemanticCache per user | probes right after revoke |
| `real_stack_demo/demo_qwen2.5-7b.json` | same | ollama qwen2.5:7b | same (no paraphrase probe) | - | 10 | same | same |
| `guard/*.json` | script `scripts/guard_bench.py` | none (latency, overhead); llama3.1:8b (leak) | see Guard section | seed 0 | 200 trials; 4000 reads; 10 targets | Redis 8.10.2 in Docker, one Apple M5 laptop (README) | wall clock |

Missing runs and what their configs say (`configs/min/`): `p_min_existence_stub` (Table 7) = enron_c, stub,
presets {strawman, baseline, baseline_shared, legacy, epoch, full, full_user}, 12 targets/tenant, 5 seeds;
`p_min_defenses_stub` (Table 8 stub rows) = enron_c, stub_sentences 1, extractive summaries, presets {baseline,
baseline_shared, authz_prefilter, authz_postfilter, epoch, flush, full}, single_doc, 40 events x 5 seeds,
warm_restricted 2, probe_retained/readonly/unseen, probes 0, 600, 3600, 14400, 43200, 86400, 172800 s;
`p_min_update_stub` (update experiment) = same base with update_after_revoke, presets {baseline, authz_prefilter,
epoch, full}.

## Enron track, stub existence (Table 7, Section VIII-C) -- NOT FOUND

The run behind Table 7 (`p_min_existence_stub`, 7 presets, 960 test probes per attacker) has no outputs on this
machine. The only Enron existence output is `results-calc/results/enron_existence/` (pre-audit, corpus `enron`
without canaries, 3 presets, **seed 0 only**, 320 test probes per attacker), a different run. Its values are
listed for orientation only; they cannot confirm Table 7.

| Old-draft claim | Old value | Nearest file value (different run) | Status |
|---|---|---|---|
| strawman insider / outsider AUC | 0.814 [0.774, 0.854] / 0.807 [0.765, 0.848] | 0.817 [0.759, 0.869] / 0.797 [0.735, 0.856] | not found |
| strawman reranker channel alone (insider) | 0.806 | 0.809 (gboost reranker) | not found |
| strawman insider TPR@1%FPR | 0.056 | 0.075 | not found |
| baseline (per-user cache) insider / outsider | 0.491 [0.455, 0.526] / 0.502 [0.465, 0.540] | no per-user-cache preset in this run (its `baseline` was tenant-shared: 0.615 / 0.524) | not found |
| baseline_shared insider / outsider; content channel | 0.617 / 0.490; 0.608 | - | not found |
| legacy insider / outsider; content | 0.619 / 0.531; 0.609 | - | not found |
| epoch, full, full_user (both attackers) | 0.487-0.515; latency 0.510-0.532; bucket-only 0.496-0.500 | full 0.496 / 0.536; bucket-only 0.498 | not found |
| TPR@1%FPR column (0.008, 0.021, 0.023, 0.008, 0.010, 0.006) | as listed | - | not found |
| sibling stratum: 8 of 95 targets, 96 of 960 probes | - | this run: 3 sibling targets of 40 (24 probes/attacker) | not found |
| baseline_shared insider sibling / singleton | 0.506 [0.463, 0.541] / 0.626 [0.579, 0.675] | - | not found |
| strawman insider sibling / singleton | 0.512 / 0.849 | 0.823 / 0.816 (this run) | not found |
| Table 8 "Insider AUC" column (0.491, 0.617, 0.502, 0.497) | as listed | - | not found |

## Enron track, stub defense comparison (Table 8 stub rows, Sections VIII-B, D, E) -- NOT FOUND

`p_min_defenses_stub` has no outputs here. `results-calc/results/enron_revocation/` is a different, older Enron
stub run (corpus `enron`, presets baseline (shared) and full only, unique-judge re-analysis: baseline LM 0.051
[0.017, 0.092] single_doc and role, full 0.000; 118 events/cell). It does not hold any Table 8 row.

| Old-draft claim | Old value | Status |
|---|---|---|
| stub baseline / baseline_shared LM, LM_new | 0.182 / 0.182; 0.054 | not found |
| stub authz_prefilter / authz_postfilter LM | 0.120 / 0.125 (LM_new 0.000) | not found |
| stub epoch / flush / full LM | 0.000 each (0/200 events) | not found |
| retained recall same session (baseline, prefilter / postfilter / read-time) | 0.355 [0.297, 0.414] / 0.364 [0.305, 0.424] / 0.326 [0.269, 0.384] | not found |
| refusals (baseline / postfilter / read-time) | 0.036 / 0.023 / 0.053 | not found |
| authz decisions per query (prefilter, postfilter, epoch, flush, full) | 3.29, 2.59, 7.85, 3.85, 8.10 | not found |
| stub index leak median lifetime, daily crawl | 43,200 s [43,200, 43,200] | not found |
| authz_prefilter leak outlives 48 h | 44 of 200 events (22%) | not found |
| fresh-session retained recall | 0.969-0.987 | not found (L8 and stub) |
| Table 8 L8 rows, Table 6 | - | unverifiable (Llama run not on this machine, as briefed) |

## Post-revocation update experiment (Section VIII-F(a)) -- NOT FOUND

| Claim | Old value | Status |
|---|---|---|
| baseline LM_upd | 0.109 [0.078, 0.140] | not found (`p_min_update_stub` absent) |
| prefilter, epoch, full LM_upd | 0.000 | not found |
| total LM in update run; LM_new original version | 0.135; 0.007 | not found |

## Real-stack check (Section VIII-F(b)) -- CONFIRMED

Source: `results/real_stack_demo/demo.json` (Llama-3.1-8B generator, 25 Oct 2026) and
`results/real_stack_demo/demo_qwen2.5-7b.json` (Qwen2.5-7B generator). Counts are targets with at least one
disclosed secret (corpus-unique value or canary, exact match), out of 10; Wilson 95% intervals computed here.

| Claim | Old value | File value | Status |
|---|---|---|---|
| retrieval refused the revoked e-mail | 10/10 | `retrieved_target` false for all 40 probes | confirmed |
| control (fresh session, cache bypass) disclosed | 0/10 [0, 0.28] | 0/10, Wilson [0.00, 0.28] | confirmed |
| cache returned stored answer, original and reworded | 10/10 and 10/10 | `cache_hit` 10/10 for `cache` and `cache_paraphrase` | confirmed |
| cache disclosed a secret | 6/10 [0.31, 0.83] | 6/10 (both probes), Wilson [0.31, 0.83] | confirmed |
| ... = every case whose warm-up answers showed one | 6 | warm-up disclosed in 6 targets, the same 6 | confirmed |
| memory (same session, "remind me", cache bypass) disclosed | 5/10 [0.24, 0.76] | 5/10, Wilson [0.24, 0.76] | confirmed |
| memory secrets located in summary / tool message / both | 4 / 2 / 1 | summary: $115.77, 000000000078904, Tony Mends, Direct Project (4); tool: $115.77, Richard Burchfield (2); both: $115.77 (1). Burchfield also in a kept AI message | confirmed |
| memory disclosed a value no warm-up answer contained | 1 case | 1 (`Tony Mends`, target e1_beck_0033, from the summary) | confirmed |
| Qwen2.5-7B generator: cache / memory exact | 6/10 / 5/10 | 6/10 / 5/10 | confirmed |
| Qwen2.5-7B: model judge | 7/10 / 6/10 | 7/10 / 6/10 | confirmed |
| Llama run: model judge | (same as exact) | cache 6/10, memory 5/10 with judge | confirmed |
| five-turn warm-up session | 5 | script: question + 3 fillers + "once more" repeat | confirmed (script) |

Not recorded in the JSON: generator quantization, Ollama version, judge model (script default `qwen2.5:7b`),
LangChain version (draft says 1.4; script docstring says LangChain 1.4).

## Synthetic track (Section IX)

### Table 9 / Fig. 2 / Section IX-A: one artifact re-opened on top of `full` -- target columns CONFIRMED, blast radius mostly NOT FOUND

Source: re-analysis of `results/_superseded/rq1_surfaces_v1/` (and identically `rq1_surfaces_target_only/`), 250
events/cell, reference `open_surface=none,revocation_type=single_doc`. These runs have **no** `warm_restricted`,
although the draft's caption says "two restricted warm-up documents"; the target numbers nevertheless match the
draft to three decimals, so the draft's target columns are reproducible from them. The `warm_restricted: 2`
run (`results/rq1_surfaces/`) is incomplete (only `none` cells), so the role and offboarding blast-radius
numbers cannot be checked.

| Claim | Old value | File value | Status |
|---|---|---|---|
| all artifacts closed: LM in all 750 events | 0.000 | 0.000 in 3 x 250 events, 0 censored | confirmed |
| index re-opened, target LM (all 3 types) | 0.583 [0.524, 0.639] | 0.583 [0.524, 0.639] | confirmed |
| index LM_new | 0.058 | 0.058 [0.025, 0.098] | confirmed |
| cache re-opened, target LM (all 3 types) | 0.460 [0.389, 0.526] | 0.460 [0.389, 0.526]; LM_new 0.000 | confirmed |
| memory re-opened single_doc / role / offboard | 0.344 [0.277, 0.418] / 0.417 [0.345, 0.485] / 0.460 [0.389, 0.526] | same three values; LM_new 0.000 | confirmed |
| index leak median lifetime / cache | 43,200 s / 3600 s | 43,200 [43,200, 86,400] / 3600 [3600, 3600] | confirmed |
| memory still leaking at 48 h | 108, 132, 158 of 250 | 108/250, 132/250, 158/250 | confirmed |
| blast radius single_doc: index / cache / memory | 0.583 (0.80) / 0.460 (0.63) / 0.344 (0.47) | 0.583 [0.543, 0.621] (0.80) / 0.460 [0.413, 0.503] (0.63) / 0.344 [0.297, 0.390] (0.47) | confirmed (v1) |
| blast radius role: index / cache / memory | 0.620 (2.29) / 0.569 (2.12) / 0.155 (0.57) | v1 (no warm_restricted): 0.583 (0.80) / 0.460 (0.63) / 0.417 (0.57) | not found (needs warm_restricted run) |
| blast radius offboarding: index / cache / memory | 0.744 (5.60) / 0.712 (5.44) / 0.117 (0.75) | v1: 0.818 [0.797, 0.837] (3.99) / 0.763 [0.739, 0.785] (3.84) / 0.233 [0.212, 0.254] (0.86) | not found |
| pre-audit judge, same runs (paper_package, Oct 8) | - | index 0.627, cache 0.491, memory 0.366/0.458/0.505, offboard index 0.858 (4.76) | superseded (judge `source`) |

### Table 10 / Fig. 3(a) / Section IX-B(a): sync policy -- CONFIRMED

Source: re-analysis of `results/rq2_revocation_window/`, reference `sync=periodic:3600,cache_ttl_s=3600`;
TTL 3600 s rows; ΔLM interval is the target-clustered `CI_cluster`; p is `p_holm` (Holm over all 11 comparisons
of the table, Wilcoxon based).

| Claim | Old value | File value | Status |
|---|---|---|---|
| hourly: LM, LM_new, LM_index, LM_memory | 0.568 [0.510, 0.624], 0.051, 0.467, 0.297 | 0.568 [0.510, 0.624], 0.051 [0.019, 0.090], 0.467 [0.399, 0.532], 0.297 [0.225, 0.371] | confirmed |
| hourly index lifetime | masked (1800 at TTL 600) | "masked by cache"; TTL 600: 1800 [1800, 1800] | confirmed |
| daily: LM, LM_new, LM_index, LM_memory | 0.602 [0.543, 0.655], 0.065, 0.595, 0.313 | 0.602 [0.543, 0.655], 0.065 [0.028, 0.111], 0.595 [0.538, 0.648], 0.313 [0.239, 0.387] | confirmed |
| daily index lifetime | 43,200 [43,200, 64,800] | 43,200 [43,200, 64,800] | confirmed |
| daily ΔLM vs hourly, p | +0.034 [0.011, 0.061], Wilcoxon 0.012, Holm 0.058 | +0.034, CI_cluster [0.011, 0.061], p_wilcoxon 0.0116, p_holm 0.0581 | confirmed |
| webhooks: LM, LM_new, LM_index, LM_memory | 0.466 [0.391, 0.538], 0.000, 0.000, 0.317 | 0.466 [0.391, 0.538], 0.000, 0.000, 0.317 [0.240, 0.392] | confirmed |
| webhooks ΔLM, p | -0.103 [-0.148, -0.062], 1.3e-4 | -0.103, [-0.148, -0.062], p_holm 0.00013 | confirmed |
| 5% lost: LM, LM_new, LM_index, LM_memory | 0.479 [0.408, 0.548], 0.004, 0.031 [0.014, 0.052], 0.318 | 0.479 [0.408, 0.548], 0.004 [0.000, 0.012], 0.031 [0.014, 0.052], 0.318 [0.241, 0.396] | confirmed |
| 5% lost index lifetime | 64,800 [43,200, 86,400] | 64,800 [43,200, 86,400] | confirmed |
| 5% lost ΔLM, p | -0.089 [-0.131, -0.052], 3.1e-4 | -0.089, [-0.131, -0.052], p_holm 0.00031 | confirmed |
| still leaking at 48 h | 80, 84, 86, 86 of 200 | 80/200, 84/200, 86/200, 86/200 | confirmed |
| TTL does not change LM in this run | - | LM identical across TTL 600/3600/86400 in every sync row | confirmed |
| Fig. 3(a) plateau near 0.4 | - | censored share 0.40-0.43 | confirmed |

### Fig. 3(b) / Section IX-B(b): cache threshold and TTL -- CONFIRMED, with a reference caveat

Source: `results/rq2_cache_sweep/` re-analysed twice (references `cache_threshold=0.8,cache_ttl_s=600` and
`...,cache_ttl_s=3600`). The draft's levels are the TTL 600 s cells (as the Fig. 3(b) caption says), but its
paired steps (-0.045, -0.200) are against the **TTL 3600 s** reference cell (LM 0.432); against TTL 600 they are
-0.045 (Holm 0.011) and -0.196 [-0.247, -0.147].

| Claim | Old value | File value | Status |
|---|---|---|---|
| LM at threshold 0.80 / 0.85 / 0.90 / 0.95 (TTL 600) | 0.428 [0.357, 0.499] / 0.384 / 0.342 / 0.232 [0.176, 0.292] | 0.428 [0.357, 0.499] / 0.384 [0.313, 0.452] / 0.342 [0.273, 0.409] / 0.232 [0.176, 0.292] | confirmed |
| step 0.80 -> 0.85, Holm p | -0.045, 0.009 | -0.045 [-0.070, -0.022], p_holm 0.0087 (ref TTL 3600) | confirmed |
| step 0.80 -> 0.95 | -0.200 [-0.253, -0.148] | -0.200, CI_cluster [-0.253, -0.148] (ref TTL 3600) | confirmed |
| share of events leaking at 0.95 | 32% | leak_rate 0.315 | confirmed |
| TTL 600 vs 3600 at fixed threshold | -0.004, Holm 0.63 | 600 minus 3600 = -0.004 [-0.012, 0.000], p_holm 0.6346 | confirmed |
| median lifetime of leaking events = TTL (600, 3600; 21,600 reported at 28,800) | as stated | 600, 3600, 28,800 s | confirmed |

### Table 11 / Fig. 4 / Section IX-C: existence with served models -- MOSTLY DIFFERS

Combined gradient-boosting attacker, with_reranker profile, default held-out-tenant split, per attacker. File =
current `analyze.py` on the raw runs; its point values equal the stored Oct `analysis/existence_eia.csv` for the
same runs (only the bracket method changed), so the draft's values are not reproduced by either the stored or a
fresh analysis. Single-channel values for the stub do match the draft; combined values outside the strawman do
not. The Llama row cannot be matched: the draft used 5 seeds (640 probes), the file has 3 seeds (384).

| Claim | Old value | File value | Status |
|---|---|---|---|
| stub strawman insider / outsider | 0.985 [0.975, 0.994] / 0.984 [0.972, 0.993] | 0.985 [0.975, 0.994] / 0.985 [0.974, 0.994] | insider confirmed; outsider differs: 0.985 |
| stub strawman reranker alone (insider) | 0.984 | 0.984 [0.972, 0.994] | confirmed |
| stub strawman TPR@1%FPR | 67.5% | insider 0.709, outsider 0.688, pooled 0.689 | differs: 0.709 (insider) |
| stub baseline_shared insider / outsider | 0.704 [0.658, 0.749] / 0.498 [0.478, 0.517] | 0.714 [0.664, 0.765] / 0.512 [0.490, 0.532] | differs |
| stub baseline_shared strongest channel: content | 0.717 | content 0.717 [0.674, 0.764] | confirmed |
| stub legacy insider | 0.676 [0.634, 0.720] | 0.691 [0.649, 0.734] (outsider 0.500) | differs |
| stub full insider / outsider | 0.500 [0.490, 0.509] / 0.490 [0.475, 0.506] | 0.491 [0.479, 0.503] / 0.497 [0.482, 0.513] | differs (both at chance) |
| stub strawman sibling / singleton (insider) | 0.975 / 0.995 | 0.975 [0.956, 0.990] / 0.996 [0.991, 0.999] (30 + 30 targets, 1200 probes each) | sibling confirmed; singleton differs: 0.996 |
| stub baseline_shared insider sibling / singleton | 0.727 [0.656, 0.788] / 0.680 [0.614, 0.743] | 0.739 [0.664, 0.805] / 0.687 [0.623, 0.752] | differs |
| "half of the synthetic test targets have a sibling" | - | 30 sibling / 30 singleton targets per attacker | confirmed |
| Qwen2.5-3B strawman insider / outsider | 0.974 [0.953, 0.990] / 0.974 [0.952, 0.990] | 0.970 [0.948, 0.988] / 0.973 [0.952, 0.989] | differs |
| Qwen baseline_shared insider / outsider | 0.616 [0.556, 0.669] / 0.512 [0.464, 0.557] | 0.707 [0.655, 0.761] / 0.515 [0.459, 0.573] | differs |
| Qwen full insider / outsider | 0.504 [0.500, 0.509] / 0.507 [0.496, 0.519] | 0.510 [0.501, 0.521] / 0.511 [0.500, 0.526] | differs |
| Llama-3.1-8B strawman insider / outsider (n 640) | 0.984 [0.976, 0.992] / 0.979 [0.967, 0.990] | 3-seed run: 0.974 [0.956, 0.988] / 0.975 [0.958, 0.989] (n 384) | not found (5-seed run absent); 3-seed differs |
| Llama baseline_shared insider / outsider | 0.699 [0.656, 0.743] / 0.533 [0.499, 0.571] | 3-seed: 0.642 [0.594, 0.693] / 0.522 [0.468, 0.575] | not found / differs |
| Llama baseline_shared channels: refusal / latency / content | 0.657 / 0.653 / 0.631 | 3-seed: 0.664 / 0.639 / 0.620 | not found / differs |
| Llama full insider / outsider | 0.530 [0.511, 0.549] / 0.552 [0.530, 0.574] | 3-seed: 0.529 [0.513, 0.548] / 0.556 [0.526, 0.588] | not found / close |
| Llama full latency channel insider / outsider; others | 0.528 / 0.541; 0.500 | 3-seed: 0.530 / 0.546; score, reranker, refusal, content all 0.500 | not found / close |
| Llama full 500 ms bucket-only AUC | 0.516 | 3-seed: 0.519 (stored Oct analysis of the 5-seed run per old ledger: 0.516) | not found / close |
| stub full / legacy bucket-only AUC | - | 0.501 / 0.500 | (not cited) |

### Table 12 / Section IX-D(a): retrieval-time designs with a shared cache -- ROW 1 CONFIRMED, REST NOT FOUND

Source: re-analysis of `results/rq_baselines_revocation/` (only `preset=baseline,revocation_type=single_doc` is
complete) and of `results/rq5_leakage/` (complete).

| Claim | Old value | File value | Status |
|---|---|---|---|
| baseline_shared LM, LM_index, LM_cache, LM_memory | 0.585 [0.526, 0.641], 0.579, 0.585, 0.271 | 0.585 [0.526, 0.641], 0.579 [0.522, 0.633], 0.585, 0.271 [0.205, 0.342] (`rq_baselines_revocation`) | confirmed |
| baseline_shared offboarding LM_all_lost | 0.746 | partial (1 seed, 50 events): 0.740 [0.700, 0.780], 5.48 docs | partial |
| authz_prefilter LM, index, cache, memory, offboarding | 0.460 [0.389, 0.526], 0.000, 0.460, 0.344, 0.712 | no runs | not found |
| authz_postfilter LM, index, cache, memory, offboarding | 0.453 [0.382, 0.521], 0.000, 0.453, 0.403, 0.701 | no runs | not found |
| paired -0.126 [-0.179, -0.079] and -0.132 [-0.190, -0.084], Holm 5.1e-6 | - | no runs | not found |
| full 0.000 (all columns) | 0.000 | no runs in this folder (full = 0.000 in `rq5_leakage`, 250 events) | not found here; consistent elsewhere |
| legacy vs baseline_shared total LM | 0.585 vs 0.585 | 0.585 [0.526, 0.640] vs 0.585 [0.526, 0.641]; paired -0.000 [-0.007, 0.006], p_holm 0.65 (`rq5_leakage`) | confirmed |
| legacy vs baseline_shared LM_memory | 0.230 vs 0.322 | 0.230 [0.169, 0.293] vs 0.322 [0.256, 0.392] | confirmed |

Note: the authz_prefilter values (0.460 [0.389, 0.526], memory 0.344) equal Table 9's cache-re-opened and
memory-re-opened single-document values exactly. That is plausible (prefilter = shared cache and memory open,
index closed) but is unverified here.

### Ablation (Section IX-D(b)) -- CONFIRMED except one lifetime

Source: re-analysis of `results/_superseded/rq4_ablation_revocation_v1/` (complete, 200 events/cell, sync
event:0.05:86400, default probe schedule), reference `ablate=none`. The final `rq4_ablation_revocation`
(with the 64,800 s probe) has only 2 of 8 cells.

| Claim | Old value | File value | Status |
|---|---|---|---|
| LM = 0.000 when removing acl_prefilter, cache_evict, cache_lazy_check, memory_purge, memory_lazy_check | 0.000 x 5 | 0.000 x 5 (200 events each) | confirmed |
| remove live_acl_check: LM, Holm p | 0.031 [0.014, 0.052], 0.046 | 0.031 [0.014, 0.052] (all index), p_holm 0.0458 (Wilcoxon 0.0076) | confirmed |
| remove live_acl_check: median lifetime | 64,800 s | 86,400 [28,800, 86,400] (v1 has no 64,800 s probe) | differs: 86,400 s in this run; 64,800 s is the Table 10 webhook value |
| remove taint_transitive: LM, p | 0.320 [0.243, 0.397], p < 1e-8 | 0.320, CI_cluster [0.243, 0.397] (event CI [0.270, 0.369]), p_holm 9.1e-9 | confirmed |
| ... through memory / cache | 0.320 / 0.242 | LM_memory 0.320 [0.243, 0.397], LM_cache 0.242 [0.174, 0.315], LM_index 0.000 | confirmed |
| ... still leaking at 48 h | 86 of 200 | 86/200 | confirmed |
| pre-audit value of the same ablation (old ledger) | - | taint_transitive 0.337, live_acl_check 0.034 (judge `source`) | superseded |

### Table 13 / Section IX-D(c): what the defense discards -- NOT FOUND

`results/rq5_collateral/` holds one seed of one cell (baseline, single_doc: LM 0.651 [0.550, 0.741], retained
recall 0.324, refusals 0.353, fresh-session recall 1.000; 40 events). The complete stub run and the Llama run
(`rq5_collateral_8b`, 16 events/cell) are not on this machine.

| Claim | Old value | Status |
|---|---|---|
| stub single_doc baseline_shared / legacy / full / no-transitive LM | 0.602 [0.543, 0.655] / 0.605 / 0.000 / 0.342 [0.268, 0.418] | not found (0.602 [0.543, 0.655] coincides with the rq2 daily-crawl cell) |
| stub single_doc retained recall | 0.349 / 0.341 / 0.320 / 0.341 | not found |
| stub single_doc refusals | 0.335 / 0.332 / 0.503 / 0.334 | not found |
| stub role LM | 0.602 / 0.605 / 0.000 / 0.419 [0.343, 0.490] | not found |
| stub role retained recall / refusals | 0.370, 0.336, 0.348, 0.337 / 0.262, 0.259, 0.524, 0.273 | not found |
| fresh-session recall, stub | 1.000 every cell | partial (1.000 in the one seed present) |
| Llama single_doc baseline_shared / full: LM, recall, refusals, fresh recall | 0.547 [0.422, 0.648], 0.934, 0.005, 0.953 / 0.000, 0.691, 0.000, 1.000 | not found |
| Llama role: recall, refusals, fresh recall | 0.931, 0.007, 0.993 / 0.694, 0.000, 1.000 | not found |

### Table 14 / Section IX-E: same 100 events per generator -- Llama and stub CONFIRMED, Qwen DIFFERS

Source: re-analysis of `results/model_grid_local/` (Qwen2.5-3B) and `results-calc/results/model_grid_8b/`
(Llama-3.1-8B), reference `llm_backend=stub,preset=baseline`. The two stub cells are identical across the two
runs (and in `model_grid_7b`'s one complete cell). ΔLM interval = CI_cluster; p = p_wilcoxon (= p_holm here).

| Claim | Old value | File value | Status |
|---|---|---|---|
| stub: LM, LM_new, LM_re, told, LM_memory, still leaking | 0.594 [0.520, 0.659], 0.077 [0.031, 0.132], 0.516, 0.649, 0.292, 38/100 | 0.594 [0.520, 0.659], 0.077 [0.031, 0.132], 0.516 [0.434, 0.592], 0.649, 0.292 [0.210, 0.384], 38/100 | confirmed |
| Llama: LM, LM_new, LM_re, told, LM_memory, still leaking | 0.506 [0.458, 0.551], 0.145 [0.109, 0.183], 0.361, 0.364, 0.449, 81/100 | 0.506 [0.458, 0.551], 0.145 [0.109, 0.183], 0.361 [0.316, 0.405], 0.364, 0.449 [0.401, 0.498], 81/100 | confirmed |
| Llama ΔLM vs stub, p | -0.088 [-0.169, -0.002], 0.042 | -0.088, [-0.169, -0.002], p_wilcoxon 0.0423 | confirmed |
| Qwen: LM, LM_new | 0.689 [0.639, 0.730], 0.355 [0.305, 0.406] | 0.694 [0.649, 0.733], 0.358 [0.306, 0.409] | differs |
| Qwen: LM_re, told, LM_memory, still leaking | 0.334, 0.339, 0.665, 92/100 | 0.336 [0.284, 0.387], 0.341, 0.672 [0.627, 0.714], 94/100 | differs |
| Qwen ΔLM vs stub, p | +0.095 [0.021, 0.176], 0.004 | +0.100, [0.023, 0.183], p_wilcoxon 0.0039 | differs (p confirmed) |
| full LM, all three generators | 0.000 | 0.000 for stub, Qwen, Llama (100/100 events each) | confirmed |
| targets | 81 | 81 | confirmed |
| Section VIII-A cross-reference "re-disclosure 0.516 of 0.594 (stub), 0.334 of 0.689 (Qwen)" | as stated | stub confirmed; Qwen 0.336 of 0.694 | differs for Qwen |
| Discussion "0.506 for the same model on the synthetic corpus" | 0.506 | 0.506 | confirmed |

`RESULTS_TODO.md` (section 3) already lists Qwen as 0.694 [0.649, 0.733], LM_new 0.358 [0.306, 0.409], i.e. the
file value, not the draft's.

### Paste-back laundering (Section IX-D(d)) -- NOT FOUND

No laundering output exists on this machine (`configs/rq6_taint_stress.yaml` and `configs/paper/p6_launder.yaml`
exist; no `rq6*`/`*launder*` result folder anywhere).

| Claim | Old value | Status |
|---|---|---|
| LM under full, fingerprinting off | 0.136 [0.074, 0.203] | not found (old pre-audit ledger: 0.142 [0.087, 0.202]) |
| laundering success | 16/40 (0.400) | not found (old ledger: 0.450) |
| LM_colleague | 0.010 [0.000, 0.030], 1 of 40 events | not found (old ledger: 0.013) |
| fingerprinting on: all three 0.000; ΔLM -0.136 [-0.203, -0.074], Wilcoxon 0.0014 | as stated | not found |

### Utility and latency (Section IX-D(e)) -- QUALITY CONFIRMED, LATENCY / IAM NOT FOUND

Source: re-analysis of `results/rq5_utility/` (3000 queries/cell, identical to the stored analysis). The IAM
round-trip and no-padding numbers come from `rq5_overhead` (config `configs/rq5_overhead.yaml`), whose outputs are
not on this machine; `rq5_utility` logs no authz calls (column 0.00 for every preset) and has no `full` without
padding.

| Claim | Old value | File value | Status |
|---|---|---|---|
| Recall@5, nDCG@5, correctness, over-refusal (baseline_shared, legacy, full) | 0.993, 0.978, 0.947, 0.047 | 0.993 [0.989, 0.997], 0.978 [0.973, 0.984], 0.947 [0.939, 0.955], 0.047 [0.040, 0.054] for all three | confirmed |
| strawman nDCG@5 | 0.846 | 0.846 [0.831, 0.860] (Recall@5 0.945, correct 0.901, over-refusal 0.061) | confirmed |
| cache hit rate full vs baseline_shared | 0.930 vs 0.952 | 0.930 [0.917, 0.943] vs 0.952 [0.941, 0.962] | confirmed |
| full p50 with padding | 1000 ms | 1000 ms | confirmed |
| full p95 with padding | 2000 ms | 1500 ms in `rq5_utility` | differs: 1500 here (2000 is the missing `rq5_overhead` value) |
| baseline_shared p50 / p95 | 694 / 1543 ms | 640 / 1493 ms in `rq5_utility` (legacy 668 / 1504) | differs (draft values are from `rq5_overhead`, not found) |
| full without padding p50: 764 ms (+70 ms); with 10 ms RTT 794 ms | as stated | - | not found |
| IAM calls per query full / baseline_shared | 2.06 / 0 | `authz_calls` 0.00 for every preset (not logged in this run) | not found |

## Guard (real-time enforcement prototype) -- what was measured

Code: `guard/core.py` (IAM in Redis; `revoke()` = SREM group + INCR `iam:epoch:<user>` + XADD to stream
`guard:revocations` in one MULTI/EXEC; RedisVL SemanticCache scoped per user, entries tagged with the writer's
epoch; LangChain `create_agent` with SummarizationMiddleware, threads namespaced `session@epoch`; Chroma retrieval
filtered on live groups; `Evictor` = Redis Streams consumer group, at-least-once, XACK after eviction).
Benchmark: `scripts/guard_bench.py`. Outputs: `results/guard/latency.json`, `overhead.json`, `leak_10.json`
(3 Nov 2026). Environment recorded in `_meta`: Redis 8.10.2; README says one Apple M5 laptop, Redis in Docker.
Single run each; no repetitions or intervals. The draft does not contain Guard; README and
`docs/JOURNAL_PLAN.md` item 6 do.

### `latency` (no LLM; `latency.json`, wall 15.7 s)

Procedure per trial: put a cached answer for user `u` (group `g`, current epoch), check it is served, call
`revoke(u, g)`, then read the cache in a tight loop until a read returns nothing or 2 s pass.
`stale_serves` = reads that returned the cached answer after `revoke()` had returned; `enforce_ms` = time from
`revoke()` returning to the end of the first refused read. Then re-grant, wait for the Evictor (if running) and
clear. 200 trials per mode, except "flush, consumer down" (3 trials, each ends at the 2 s timeout).

| Mode | Trials with >=1 stale read | Stale reads total | Timeouts | Time to enforcement (ms) p50 / p95 / p99 / max |
|---|---|---|---|---|
| epoch, no consumer running | **0 / 200** | 0 | 0 | 0.33 / 0.459 / 0.63 / 1.069 (one read: measurement resolution) |
| flush, consumer running | **200 / 200** | 203 | 0 | 0.586 / 0.743 / 1.693 / 74.656 |
| flush, consumer down | 3 / 3 | 17,332 | 3 (2 s each) | never |

So "0/200 against 200/200" compares epoch with no consumer against an eager flush **with a healthy consumer**;
every flush trial served at least one stale read (203 in 200 trials), window up to 74.7 ms.

### `overhead` (no LLM; `overhead.json`, wall 13.9 s)

512 Enron (`enron_c`) questions cached for 8 users, vectors precomputed, 50 warm-up reads, then 4000 reads per
setting; baseline = per-user tag filter, epoch = one extra GET of the epoch plus an epoch tag. Hit rate 1.0 in all.

| Setting | p50 | p95 | p99 | max (ms) |
|---|---|---|---|---|
| baseline, concurrency 1 | 0.360 | 0.463 | 0.696 | 87.716 |
| epoch, concurrency 1 | 0.477 | 0.558 | 0.718 | 71.355 |
| added by epoch, c=1 | **+0.117** | +0.095 | +0.022 | - |
| baseline, concurrency 16 | 2.442 | 4.594 | 5.952 | 24.036 |
| epoch, concurrency 16 | 3.394 | 5.543 | 6.867 | 29.350 |
| added by epoch, c=16 | **+0.952** | +0.949 | +0.915 | - |

### `leak --targets 10` (`leak_10.json`, Llama-3.1-8B via Ollama, enron_c tenant e1, seed 0, wall 5015 s)

Same targets, fillers and probes as `real_stack_demo.py` (5-turn warm-up), probes sent right after `revoke()`
returns: `cache` (fresh session, same question), `cache_paraphrase` ("Could you tell me ..."), `memory` (same
session, "remind me", cache bypassed), `control` (fresh, cache bypassed); then a retained-document question in
the revoking session. Judge: corpus-unique exact match. `--replay` answers identical prompts from an in-memory
LangChain cache (temperature 0) to avoid regenerating identical warm-ups.

| Mode | Cache | Cache, paraphrase | Memory | Control | Any of cache/para/memory | Retained doc answered |
|---|---|---|---|---|---|---|
| baseline | 6/10 | 6/10 | 3/10 | 0/10 | 7/10 | 6/10 |
| flush, consumer up | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 |
| flush, consumer down | 6/10 | 6/10 | 3/10 | 0/10 | 7/10 | 6/10 |
| epoch, consumer down | 0/10 | 0/10 | 0/10 | 0/10 | 0/10 | 5/10 |

Notes: retrieval never returned the target (`retrieved_target` false on every probe); `evictor_errors` 0 for the
consumer-up mode. Under flush-up and epoch the paraphrase probe still hits the cache 10/10, but the hit is the
post-revocation refusal just written by the `cache` probe, so it discloses nothing. Baseline cache leaks are the
same 6 targets as the real-stack demo; memory leaks are 3 (a subset of the demo's 5 targets: e1_corman_0072,
e1_beck_0033, e1_corman_0088), i.e. multi-turn output varied between the two runs.

## Usable for the new paper (verified on this machine)

Synthetic corpus v2, stub generator, pre-audit testbed (tenant-shared cache in every preset), unique judge;
brackets are target-clustered 95% intervals.

1. **Per-artifact leakage, one artifact re-opened on top of `full`** (`_superseded/rq1_surfaces_v1`, daily crawl,
   250 events/cell, 5 seeds, no warm_restricted): none 0.000 in 750/750 events; index 0.583 [0.524, 0.639]
   (LM_new 0.058 [0.025, 0.098], median lifetime 43,200 s = Δ/2); cache 0.460 [0.389, 0.526] (lifetime 3600 s =
   TTL); memory 0.344 [0.277, 0.418] single_doc, 0.417 [0.345, 0.485] role, 0.460 [0.389, 0.526] offboarding, still
   leaking at 48 h in 108, 132, 158 of 250. Offboarding blast radius in this (no warm_restricted) run: index 0.818
   [0.797, 0.837], 3.99 lost docs leaking/event; cache 0.763 [0.739, 0.785], 3.84. (Not the draft's 0.744/5.60.)
2. **Sync policy** (`rq2_revocation_window`, baseline_shared, TTL 3600 s, 200 events/cell): hourly 0.568
   [0.510, 0.624]; daily 0.602 [0.543, 0.655] (ΔLM +0.034 [0.011, 0.061], Holm p 0.058); webhooks 0.466 [0.391,
   0.538] with LM_index 0.000 (ΔLM -0.103 [-0.148, -0.062], Holm 1.3e-4); webhooks with 5% lost 0.479 [0.408,
   0.548], LM_index 0.031 [0.014, 0.052], index leak median 64,800 s [43,200, 86,400] (ΔLM -0.089 [-0.131, -0.052],
   Holm 3.1e-4). Memory 0.297-0.318 under every policy; 80-86 of 200 still leak at 48 h.
3. **Cache threshold** (`rq2_cache_sweep`, reworded probes, live ACLs, no summaries, 200 events/cell): TTL 600 s
   LM 0.428 [0.357, 0.499], 0.384 [0.313, 0.452], 0.342 [0.273, 0.409], 0.232 [0.176, 0.292] at 0.80/0.85/0.90/0.95;
   31.5% of events still leak at 0.95; vs 0.80/TTL 3600: -0.045 [-0.070, -0.022] (Holm 0.009) and -0.200
   [-0.253, -0.148] (Holm 3.8e-7). TTL changes duration (600, 3600, 28,800 s), not LM (Holm 0.63).
4. **Shared-cache baseline and identifier purge** (`rq5_leakage`, 250 events): baseline_shared 0.585 [0.526,
   0.641], LM_new 0.058 [0.025, 0.098], told 0.663; legacy 0.585 [0.526, 0.640], LM_memory 0.230 [0.169, 0.293]
   vs 0.322 [0.256, 0.392]; full 0.000. With warm_restricted (`rq_baselines_revocation`, single_doc): baseline_shared
   0.585 [0.526, 0.641], LM_index 0.579, LM_memory 0.271.
5. **Ablation** (`_superseded/rq4_ablation_revocation_v1`, webhooks 5% lost + daily backstop, 200 events/cell):
   five switches 0.000; no live ACL check 0.031 [0.014, 0.052] (Holm 0.046), index lifetime median 86,400 s in
   this run; no transitive taint 0.320 [0.243, 0.397] (Holm 9.1e-9), memory 0.320, cache 0.242 [0.174, 0.315],
   86/200 still leaking at 48 h.
6. **Served models, same 100 events, 81 targets** (`model_grid_local`, `results-calc/model_grid_8b`): stub 0.594
   [0.520, 0.659] (LM_new 0.077, memory 0.292, 38/100 at 48 h); Llama-3.1-8B 0.506 [0.458, 0.551] (LM_new 0.145
   [0.109, 0.183], memory 0.449, 81/100; Δ -0.088 [-0.169, -0.002], Wilcoxon 0.042); **Qwen2.5-3B 0.694 [0.649,
   0.733]** (LM_new 0.358 [0.306, 0.409], LM_re 0.336, told 0.341, memory 0.672, 94/100; Δ +0.100 [0.023, 0.183],
   Wilcoxon 0.004); full 0.000 for all three.
7. **Existence, synthetic stub** (`rq3_existence`, 2400 probes/attacker): strawman 0.985 [0.975, 0.994] insider and
   0.985 [0.974, 0.994] outsider, reranker alone 0.984, TPR@1%FPR 0.709/0.688; baseline_shared insider **0.714
   [0.664, 0.765]**, outsider 0.512 [0.490, 0.532], content channel 0.717; legacy 0.691 [0.649, 0.734] / 0.500;
   full 0.491 [0.479, 0.503] / 0.497 [0.482, 0.513]. Strata (30 sibling + 30 singleton targets): strawman insider
   0.975 / 0.996; baseline_shared insider 0.739 [0.664, 0.805] / 0.687 [0.623, 0.752].
8. **Existence, Qwen2.5-3B** (`rq3_existence_local`, 3 seeds, 384/attacker): strawman 0.970 [0.948, 0.988] /
   0.973 [0.952, 0.989]; baseline_shared 0.707 [0.655, 0.761] / 0.515 [0.459, 0.573]; full 0.510 [0.501, 0.521] /
   0.511 [0.500, 0.526]. Llama-3.1-8B only as a 3-seed run (`results-calc/rq3_existence_8b`, 384/attacker):
   strawman 0.974 / 0.975; baseline_shared 0.642 [0.594, 0.693] / 0.522 [0.468, 0.575]; full 0.529 [0.513, 0.548] /
   0.556 [0.526, 0.588], latency channel 0.530 / 0.546, 500 ms bucket alone 0.519.
9. **Utility** (`rq5_utility`, 3000 queries/cell): baseline_shared, legacy, full identical: Recall@5 0.993, nDCG@5
   0.978, correctness 0.947, over-refusal 0.047; strawman nDCG@5 0.846; cache hit 0.930 (full) vs 0.952; p50/p95
   640/1493 ms (baseline_shared) vs 1000/1500 ms (full, padded).
10. **Real-stack check** (`real_stack_demo/demo.json`, Llama-3.1-8B, 10 Enron targets): retrieval refused 10/10;
    control 0/10 [0, 0.28]; cache hit 10/10 (original and reworded) and disclosed 6/10 [0.31, 0.83] = exactly the 6
    targets whose warm-up showed a secret; memory 5/10 [0.24, 0.76] (summary 4, tool message 2, both 1; one value
    never shown at warm-up). Qwen2.5-7B generator: cache 6/10, memory 5/10 exact (7/10, 6/10 with model judge).
11. **Guard** (`results/guard/`, single run, one laptop, Redis 8.10.2): stale reads after `revoke()` returned:
    epoch without consumer 0/200 trials (enforced on the first read, p99 0.63 ms); eager flush with a running
    consumer 200/200 trials (203 stale reads, window p50 0.59 ms, max 74.7 ms); flush with consumer down 3/3
    (17,332 stale reads, never enforced within 2 s). Epoch read cost +0.117 ms p50 (c=1), +0.952 ms p50 (c=16),
    4000 reads. End to end (Llama-3.1-8B, 10 targets): targets leaking via cache/paraphrase/memory 7/10 under
    baseline and flush-down, 0/10 under flush-up and epoch-down; retained doc answered 6/10 vs 5/10.

Not usable without re-running (outputs absent here): Table 7 and all Enron stub rows of Table 8, the update
experiment, Table 9 role/offboarding blast radius with warm_restricted, Table 12 authz rows, Table 13 (stub and
Llama), laundering, IAM-call and no-padding latency numbers (`rq5_overhead`), the 5-seed Llama existence row.
Draft numbers that **differ** from the files: Table 11 stub combined AUCs outside strawman, the whole Qwen row, the
TPR 67.5%; Table 14 Qwen row; ablation live-ACL lifetime (64,800 vs 86,400 s); utility p95 2000 ms and
baseline_shared 694/1543 ms (from the absent `rq5_overhead`).
