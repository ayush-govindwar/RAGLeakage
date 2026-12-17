# p9_exactness_pilot

seeds: [0, 1]

## Revocation window

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | LM_cache | LM_index | LM_memory | leak_rate | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s | leak_rate_ub95 | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=epoch | 10 | 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.282 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/10 | n/a | 43200 | 0.308 | 0.017 | 0.00 | 0.00 | 0.170 | 2.50 | 3 | 8.35 | 0.217 [0.050, 0.383] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |
| preset=full_user | 10 | 10 | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.100] | 0.282 | 0.033 [0.000, 0.100] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.033 [0.000, 0.100] | 0.100 | 0.033 [0.000, 0.100] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | n/a | 43200 | 0.445 | 0.800 | 0.00 | 0.00 | 0.170 | 4.16 | 17 | 9.91 | 0.167 [0.000, 0.333] | 0.975 [0.925, 1.000] | 0.700 [0.450, 0.900] |
| preset=rederive | 10 | 10 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.282 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.100 | 0.050 [0.000, 0.150] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | n/a | 43200 | 0.445 | 0.800 | 7.20 | 6.60 | 0.170 | 11.36 | 19 | 11.86 | 0.383 [0.183, 0.600] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |
| world=never_granted | 10 | 10 | 0.050 [0.000, 0.150] | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 [0.000, 0.150] | 0.000 [0.000, 0.000] | 0.000 | 0.050 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.050 [0.000, 0.150] | 0.100 | 0.050 [0.000, 0.150] | 0.10 | 0 [0, 0] | inf [inf, inf] | 1/10 | n/a | 43200 | 0.445 | 0.000 | 0.00 | 0.00 | 0.050 | 11.36 | 19 | 37.07 | 0.383 [0.183, 0.600] | 1.000 [1.000, 1.000] | 0.000 [0.000, 0.000] |
| memory_drop_orphans=True | 10 | 10 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.282 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/10 | n/a | 43200 | 0.308 | 0.800 | 0.00 | 0.00 | 0.170 | 4.16 | 17 | 9.91 | 0.217 [0.050, 0.383] | 0.975 [0.925, 1.000] | 0.000 [0.000, 0.000] |

Paired difference in event LM (same seeds and events):

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | p_holm | pairs | targets |
|---|---|---|---|---|---|---|---|---|
| preset=full_user | preset=epoch | 0.033 [0.000, 0.100] | [0.000, 0.100] | 0.7090 | 1.0000 | 1.0000 | 10 | 10 |
| preset=rederive | preset=epoch | 0.050 [0.000, 0.150] | [0.000, 0.150] | 0.7050 | 1.0000 | 1.0000 | 10 | 10 |
| world=never_granted | preset=epoch | 0.050 [0.000, 0.150] | [0.000, 0.150] | 0.7050 | 1.0000 | 1.0000 | 10 | 10 |
| memory_drop_orphans=True | preset=epoch | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 10 | 10 |

CI: event-level bootstrap; CI_cluster: bootstrap over target documents. p: bootstrap (resolution 1/2000); p_wilcoxon: Wilcoxon signed-rank on per-target mean differences, zero differences dropped; p_holm: Holm-adjusted over this table.

Exactness against the never-granted world (same events, the grant never existed): share of post-revocation probes answered with the same text, and the paired change in retained-document recall and refusals in the revoking session (negative recall = over-forgetting; intervals clustered by target). Leakage in a never-granted cell is a judge false positive.

| cell | vs | agree_same_session | agree_fresh_session | delta_LM | delta_retained_recall_same | delta_retained_refusal_same | delta_bystander_recall |
|---|---|---|---|---|---|---|---|
| preset=epoch | world=never_granted | 0.000 | 0.727 | -0.050 [-0.150, 0.000] | -0.167 [-0.433, 0.050] | 0.000 [0.000, 0.000] |  |
| preset=full_user | world=never_granted | 0.100 | 0.767 | -0.017 [-0.150, 0.100] | -0.217 [-0.450, -0.050] | 0.700 [0.450, 0.900] |  |
| preset=rederive | world=never_granted | 1.000 | 1.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] |  |
| memory_drop_orphans=True | world=never_granted | 0.114 | 0.767 | -0.050 [-0.150, 0.000] | -0.167 [-0.433, 0.050] | 0.000 [0.000, 0.000] |  |

LM, LM_new, LM_re and per-surface intervals are clustered by target document. Judge mode: unique.

Figures: rq2_survival.png, rq1_surfaces.png
