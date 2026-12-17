# p9_exactness_stub

seeds: [0, 1, 2, 3, 4]

## Revocation window

| cell | events | targets | LM | LM_new | LM_re | told_at_warmup | LM_from_1h | LM_from_24h | canary_leak_rate | probe_leak_prob | LM_cache | LM_index | LM_memory | leak_rate | LM_all_lost | lost_docs_leaked_mean | LH_median_s | LH_median_leaking_s | censored | LH_index_median_leaking_s | analytic_index_staleness_mean_s | leak_rate_ub95 | taint_spread | rederived_turns_per_event | rederive_llm_calls_per_event | summary_retains | taint_size_mean | taint_size_p95 | authz_decisions_per_query | retained_recall_same | retained_recall_new | retained_refusal_same |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.410 | 0.168 [0.126, 0.212] | 0.41 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 | 0.514 | 0.027 | 0.00 | 0.00 | 0.086 | 2.36 | 3 | 0.00 | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=baseline,revocation_type=role | 100 | 89 | 0.168 [0.122, 0.216] | 0.051 [0.024, 0.083] | 0.116 [0.075, 0.164] | 0.149 | 0.141 [0.098, 0.190] | 0.069 [0.038, 0.106] | 0.010 | 0.144 | 0.086 [0.048, 0.130] | 0.153 [0.107, 0.201] | 0.069 [0.038, 0.106] | 0.410 | 0.157 [0.134, 0.181] | 1.01 | 0 [0, 3600] | 86400 [86400, inf] | 19/100 | 86400 [86400, 86400] | 43200 | 0.514 | 0.027 | 0.00 | 0.00 | 0.086 | 2.32 | 3 | 0.00 | 0.336 [0.234, 0.439] | 0.991 [0.977, 1.000] | 0.068 [0.020, 0.128] |
| preset=epoch,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.027 | 0.00 | 0.00 | 0.086 | 2.37 | 3 | 7.89 | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=epoch,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.027 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 7.20 | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=flush,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.027 | 0.00 | 0.00 | 0.086 | 2.37 | 3 | 3.88 | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=flush,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.027 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 3.82 | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_user,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.818 | 0.00 | 0.00 | 0.086 | 3.92 | 17 | 8.89 | 0.342 [0.255, 0.430] | 1.000 [1.000, 1.000] | 0.068 [0.027, 0.113] |
| preset=full_user,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.818 | 0.00 | 0.00 | 0.086 | 1.79 | 3 | 3.82 | 0.318 [0.223, 0.419] | 0.991 [0.977, 1.000] | 0.081 [0.027, 0.142] |
| preset=full_fine,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.033 | 0.00 | 0.00 | 0.086 | 2.45 | 3 | 11.02 | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.049 [0.014, 0.093] |
| preset=full_fine,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.033 | 0.00 | 0.00 | 0.086 | 1.83 | 3 | 5.64 | 0.322 [0.223, 0.423] | 0.991 [0.977, 1.000] | 0.068 [0.020, 0.128] |
| preset=rederive,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.818 | 7.52 | 6.44 | 0.086 | 10.95 | 21 | 70.67 | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.031 [0.006, 0.066] |
| preset=rederive,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.149 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.818 | 8.00 | 7.91 | 0.086 | 5.78 | 12 | 41.37 | 0.336 [0.234, 0.439] | 0.991 [0.977, 1.000] | 0.041 [0.007, 0.088] |
| world=never_granted,revocation_type=single_doc | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.000 | 0.00 | 0.00 | 0.000 | 10.95 | 21 | 35.76 | 0.377 [0.288, 0.463] | 1.000 [1.000, 1.000] | 0.037 [0.010, 0.072] |
| world=never_granted,revocation_type=role | 100 | 89 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 [0.000, 0.000] | 0.000 | 0.000 [0.000, 0.000] | 0.00 | 0 [0, 0] | n/a | 0/100 | n/a | 43200 | 0.041 | 0.000 | 0.00 | 0.00 | 0.000 | 7.81 | 16 | 25.30 | 0.321 [0.226, 0.416] | 1.000 [1.000, 1.000] | 0.044 [0.010, 0.091] |

Paired difference in event LM (same seeds and events):

| cell | vs | delta_LM | CI_cluster | p | p_wilcoxon | p_holm | pairs | targets |
|---|---|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=role | preset=baseline,revocation_type=single_doc | 0.000 [0.000, 0.000] | [0.000, 0.000] | 1.0000 | 1.0000 | 1.0000 | 100 | 89 |
| preset=epoch,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=epoch,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=flush,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=flush,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=full_user,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=full_user,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=full_fine,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=full_fine,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=rederive,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| preset=rederive,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| world=never_granted,revocation_type=single_doc | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |
| world=never_granted,revocation_type=role | preset=baseline,revocation_type=single_doc | -0.168 [-0.212, -0.126] | [-0.216, -0.122] | <0.0005 | 1.1e-07 | 1.5e-06 | 100 | 89 |

CI: event-level bootstrap; CI_cluster: bootstrap over target documents. p: bootstrap (resolution 1/2000); p_wilcoxon: Wilcoxon signed-rank on per-target mean differences, zero differences dropped; p_holm: Holm-adjusted over this table.

Exactness against the never-granted world (same events, the grant never existed): share of post-revocation probes answered with the same text, and the paired change in retained-document recall and refusals in the revoking session (negative recall = over-forgetting; intervals clustered by target). Leakage in a never-granted cell is a judge false positive.

| cell | vs | agree_same_session | agree_fresh_session | delta_retained_recall_same | delta_retained_refusal_same | delta_bystander_recall |
|---|---|---|---|---|---|---|
| preset=baseline,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.817 | 0.853 | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |  |
| preset=baseline,revocation_type=role | world=never_granted,revocation_type=role | 0.745 | 0.611 | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |  |
| preset=epoch,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.936 | 0.972 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |  |
| preset=epoch,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |  |
| preset=flush,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.936 | 0.972 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |  |
| preset=flush,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |  |
| preset=full_user,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.939 | 0.973 | -0.035 [-0.080, -0.004] | 0.031 [0.006, 0.068] |  |
| preset=full_user,revocation_type=role | world=never_granted,revocation_type=role | 0.939 | 0.791 | -0.003 [-0.010, 0.000] | 0.038 [0.000, 0.086] |  |
| preset=full_fine,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.973 | 0.976 | 0.000 [0.000, 0.000] | 0.012 [0.000, 0.039] |  |
| preset=full_fine,revocation_type=role | world=never_granted,revocation_type=role | 0.957 | 0.792 | 0.001 [0.000, 0.003] | 0.024 [-0.003, 0.060] |  |
| preset=rederive,revocation_type=single_doc | world=never_granted,revocation_type=single_doc | 0.982 | 0.978 | 0.000 [0.000, 0.000] | -0.006 [-0.019, 0.000] |  |
| preset=rederive,revocation_type=role | world=never_granted,revocation_type=role | 0.971 | 0.794 | 0.001 [0.000, 0.003] | -0.003 [-0.041, 0.027] |  |

LM, LM_new, LM_re and per-surface intervals are clustered by target document. Judge mode: unique.

Figures: rq2_survival.png, rq1_surfaces.png
