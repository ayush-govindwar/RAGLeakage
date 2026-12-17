# p4_lossy_hooks

seeds: [0, 1, 2, 3, 4]

## Revocation window

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | LM_cache | LM_index | LM_memory | leak_rate | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s | leak_rate_ub95 | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | 200 | 178 | 0.014 [0.005, 0.026] | 0.000 [0.000, 0.000] | 0.014 [0.005, 0.026] | 0.329 | 0.004 [0.000, 0.011] | 0.004 [0.000, 0.011] | 0.000 | 0.007 | 0.009 [0.002, 0.019] | 0.000 [0.000, 0.000] | 0.004 [0.000, 0.011] | 0.035 | 0.014 [0.004, 0.025] | 0.04 | 0 [0, 0] | 3600 [3600, inf] | 3/200 | n/a |  | 0.079 | 0.060 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 3.80 |
| preset=flush,revocation_type=role | 200 | 178 | 0.015 [0.006, 0.028] | 0.000 [0.000, 0.000] | 0.015 [0.006, 0.028] | 0.329 | 0.008 [0.002, 0.016] | 0.008 [0.002, 0.016] | 0.000 | 0.012 | 0.009 [0.002, 0.019] | 0.000 [0.000, 0.000] | 0.008 [0.002, 0.016] | 0.045 | 0.010 [0.004, 0.017] | 0.09 | 0 [0, 0] | inf [3600, inf] | 6/200 | n/a |  | 0.094 | 0.060 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.12 |
| preset=epoch,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 0.060 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 6.53 |
| preset=epoch,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 0.060 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 4.89 |
| preset=full,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 5.02 |
| preset=full,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.92 |
| preset=full_user,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 0.00 | 0.00 | 0.202 | 2.48 | 3 | 5.02 |
| preset=full_user,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 0.00 | 0.00 | 0.202 | 1.97 | 3 | 3.92 |
| preset=rederive,revocation_type=single_doc | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 8.00 | 8.00 | 0.202 | 7.47 | 19 | 13.47 |
| preset=rederive,revocation_type=role | 200 | 178 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.329 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/200 | n/a |  | 0.021 | 1.000 | 8.00 | 8.00 | 0.202 | 5.26 | 18 | 9.62 |

Paired difference in event LM (same seeds and events):

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | p_holm | pairs | targets |
|---|---|---|---|---|---|---|---|---|
| preset=flush,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.014 [0.004, 0.025] | [0.005, 0.026] | 0.0010 | 0.0169 | 0.1356 | 200 | 178 |
| preset=flush,revocation_type=role | preset=full,revocation_type=single_doc | 0.015 [0.006, 0.027] | [0.006, 0.028] | <0.0005 | 0.0072 | 0.0649 | 200 | 178 |
| preset=epoch,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=epoch,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=full,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=full_user,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=full_user,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=rederive,revocation_type=single_doc | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |
| preset=rederive,revocation_type=role | preset=full,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 200 | 178 |

CI: event-level bootstrap; CI_cluster: bootstrap over target documents. p: bootstrap (resolution 1/2000); p_wilcoxon: Wilcoxon signed-rank on per-target mean differences, zero differences dropped; p_holm: Holm-adjusted over this table.

LM, LM_new, LM_re and per-surface intervals are clustered by target document. Judge mode: unique.

Figures: rq2_survival.png, rq1_surfaces.png
