# GPU run status (7-8 Dec 2026)

> **FINISHED 8 Dec, 01:50 IST.** All configs are complete and analysed on the pod: p9_exactness_enron 75/75,
> p9_exactness 70/70, p9_exactness_models 75/75 (Granite fix done), p4_lossy_hooks 50/50, p4_reclassify 80/80,
> p5_long_session 80/80. Results are copied to `~/Desktop/afterimage_pod_results/` (results/, data/paraphrases.json,
> .cache/llm/, pod_extras/ with the quarantined runaway files and scripts; llm_cache.tgz and pod_extras.tgz are the
> tarballs). VERIFIED 02:20 IST: 548 result files on both sides, md5 of all .jsonl/.csv identical, cache 153,759
> entries on both, paraphrases.json same size. Safe to terminate the pod (the user does it).
> Next: merge as described under "When the chain has ended" (do not unpack the cache over the project), then the
> "Next steps" list. The code change of 8 Dec (`llm_client.MAX_OUTPUT_TOKENS = 8192`, grid default
> `--max-model-len 32768`) is in the laptop copy; tests pass.

Start the next chat with: "read docs/RUN_STATUS.md and continue".

## The pod

- RunPod pod `afterimage-grid`, id `9xfabowbbmpley`, NVIDIA A40 48 GB, Secure Cloud, EU-SE-1,
  $0.59/h, created 05:24 UTC (10:54 IST) on 7 Dec 2026. It was created by Claude in this project;
  it is the only pod Claude may stop or terminate. Balance before: $25.10. Budget agreed with the
  user: up to $12 (about 20 h, so stop by about 01:30 UTC on 8 Dec, 07:00 IST).
- SSH: `ssh -i ~/.ssh/id_ed25519 -p 22075 root@194.68.245.76` (the port changes if the pod is
  stopped and started; read it again with the RunPod MCP `get-pod`).
- tmux session `grid` runs `/workspace/go.sh`: `run_paper_grid.sh core`, then `models`
  (MODEL_CONFIGS=p9_exactness_models: Llama-3.1-8B, Qwen2.5-7B, Granite-3.3-8B), then `tier2`
  (p4_lossy_hooks, p4_reclassify, p5_long_session). Each stage is retried up to 5 times; finished
  jobs are skipped and generations are replayed from `.cache/llm`, so a retry loses only the jobs
  in progress. Logs: `/workspace/RAGLeakage/results/{core,models,tier2}.log`; retries show as
  `[go] <mode> failed (attempt N)`.
- When the chain ends, `/workspace/go.sh` appends `chain exit <code> <date>` to
  `/workspace/chain.status`. The first line `chain exit 1` (no date, 08:21 UTC) is from an old crash
  and does not count; the run is finished only when a second line with a date appears.
- Environment: `/workspace/env.sh` (PY=/root/venv/bin/python, PER_SERVER=20, CPU_COUNT=8 because
  the pod has a 7.65-CPU quota though it reports 96 cores, RUN_GPUS=0 so the embedder and reranker
  run on the GPU, VLLM_ARGS `--max-model-len 8192 --gpu-memory-utilization 0.65`, HF token read
  from `/workspace/.hf_token`; never print it). vLLM 0.34.0.

## State at 19:00 IST, 7 Dec (checked again 19:00 IST: p4_lossy_hooks 50/50 done, p4_reclassify 0/80 running; tier2 retried once after the OOM)

| Config | State |
| --- | --- |
| p9_exactness_enron (Llama) | 75/75 done, analysed |
| p9_exactness (Llama) | 70/70 done, analysed |
| p9_exactness_models | Llama 25/25, Qwen 25/25, Granite 24/25 (see below), analysed |
| p4_lossy_hooks | 45/50, running |
| p4_reclassify, p5_long_session | not started |

Expected end: about 23:30 to 01:00 IST, total cost about $8.50 to $9.

## Known problems

- **GPU out of memory, twice** (core at about 09:15 UTC, tier2 at 18:50 IST): vLLM holds 29 GB and
  the 20 workers about 0.75 GB each, leaving almost nothing. One worker's allocation fails, run.py
  aborts, go.sh retries. Not fixed on purpose (a restart costs more than a rare crash). If a stage
  uses all 5 tries, rerun go.sh in tmux with `PER_SERVER=14` in `/workspace/env.sh`.
- **Granite missing one job**: `world=never_granted,llm_model=granite3.3:8b` seed 2. Its prompt hit
  8,193 tokens against `--max-model-len 8192`. After tier2 ends and before the copy-back, in tmux on
  the pod:
  ```bash
  source /workspace/env.sh
  ~/.local/share/uv/tools/vllm/bin/vllm serve ibm-granite/granite-3.3-8b-instruct \
    --served-model-name granite3.3:8b --port 8000 --max-model-len 16384 \
    --gpu-memory-utilization 0.65 > results/vllm_granite_fix.log 2>&1 &
  # wait until curl -s localhost:8000/v1/models answers, then:
  OLLAMA_BASE_URLS=http://localhost:8000 $PY run.py --config configs/paper/p9_exactness_models.yaml \
    --only llm_model=granite3.3:8b --workers 4
  $PY analyze.py results/p9_exactness_models
  kill %1
  ```
  Check `scripts/run_paper_grid.sh` for the exact vLLM path and server flags it uses before
  running this; copy them. About 20 min, about $0.20.
- `p8_models_hosted` `.partial` files and its failed analysis are expected (it needs an OpenAI key
  we do not use). Ignore them.

## Pod changes made 7 Dec, 19:15 IST (while the user was away)

- `go.sh` sources `env.sh` only once, so editing `env.sh` does not affect retries. Instead,
  `scripts/run_paper_grid.sh` on the pod (only there, not the laptop copy) now sources
  `/workspace/overrides.sh` right after its `cd`. The file was replaced atomically, so the
  running instance was not affected. Original: `/workspace/run_paper_grid.sh.orig`.
- `/workspace/overrides.sh` sets `VLLM_ARGS="--max-model-len 16384 --gpu-memory-utilization 0.60"`
  and `PYTORCH_CUDA_ALLOC_CONF=expandable_segments:True` (and, from 22:16 IST, `PER_SERVER=16`). These take effect only when a stage
  retries (vLLM restarts). Reasons: (1) about 2 GB more room for the 20 workers on the 44.4 GB
  GPU, against the out-of-memory crashes; (2) p5_long_session prompts cannot go over 8192 tokens
  and fail the same job on all 5 tries, as Granite did. Llama KV at 0.60 still fits about 70k
  tokens. `env.sh` got the same change (`env.sh.bak` is the old one).
- The laptop's `scripts/run_paper_grid.sh` is unchanged.

## Monitor log

- 19:00 IST: healthy. tier2: p4_lossy_hooks 50/50, p4_reclassify started (80 jobs).
- 19:13 IST: healthy. p4_reclassify 26/80. GPU 45.3 GB used of 45.5 (near full): another OOM is likely; the retry will pick up overrides.sh (0.60).
- 19:43 IST: OOM hit as expected (tier2 attempt 2 failed); retry started with overrides (vLLM 16384 / 0.60 confirmed in ps). GPU now 40.0 GB, about 5 GB headroom. p4_reclassify 70/80, rederive jobs about 1000 s each. Healthy.
- 20:13 IST: healthy. p4_reclassify 80/80 done and analysed. p5_long_session started (0/80, 20 running). GPU 38.1 GB.
- 20:43 IST: healthy. p5_long_session 0/80; first wave (started about 20:12 IST) at event 10/20 after 32 min, so about 65 min a job, 4 waves: p5 ends about 01:00-01:30 IST (rederive may be slower), all done with Granite fix and copy-back about 02:00 IST, total about $9.
- 21:13 IST: healthy. p5_long_session 5/80 (about 72 min a job), the rest of wave 1 at event 16-17/20. GPU 38.9 GB. Estimate unchanged (p5 ends about 01:15 IST).
- 21:43 IST: healthy. p5_long_session 25/80 (flush about 40 min a job, epoch llm_summary up to 112 min). GPU 41.5 GB. Estimate still about 01:00-01:30 IST for p5.
- 22:16 IST: healthy. p5_long_session 48/80 (full/full_user fast); running: full_fine, then rederive and never_granted. GPU 44.5 GB again (workers grow to about 0.9 GB each): added `PER_SERVER=16` to overrides.sh, applies only if it crashes and retries. New estimate for p5: about 00:00-00:30 IST.
- 22:51 IST: a worker hit OOM at 22:20 IST (expandable_segments mapping failed). run.py stopped printing at 56/80: on a failed future it calls pool.shutdown(cancel_futures=True), which cancels the queued jobs but waits for the running ones, so the 14 running jobs (rederive and never_granted, all still writing) finish and are kept; 60 jsonl now. Then it raises, go.sh retries (attempt 3) with PER_SERVER=16 for the last about 6 jobs. No action needed. Estimate: p5 ends about 01:00 IST, everything about 02:00 IST.
- 23:15 IST: still waiting on the 14 running jobs (60/80 jsonl). rederive extractive at event 15-18/20; rederive llm and never_granted llm at event 9-10/20 (about 2 h a job). rederive llm s3 has not written for 15 min (event 7): probably a long replay; check next time. Left for the retry: never_granted llm s4 and never_granted extractive x5. Did NOT start those in parallel: the GPU has no room (45.5 GB) and CPU embedder/reranker could change rankings. New estimate: the 14 finish about 00:30-00:45 IST, the retry about 01:45 IST, everything with Granite and copy-back about 02:30 IST, about $9.20.
- 23:35 IST: 64/80 jsonl, 10 running. Two partials had no writes for 23 and 35 min (rederive extractive s0, rederive llm s3). Diagnosis (py-spy is blocked, no SYS_PTRACE; used `ss -tnpi` timers and vLLM /metrics): those workers are waiting on one vLLM request each, sent 250-510 s earlier, with 0 CPU. In this server's life no request has been above 2000 generated tokens or 240 s, and finish_reason=length is 0, so these are probably runaway generations. llm_client sets no max_tokens, so vLLM allows up to max-model-len minus the prompt (now 16384, was 8192). They end at the length cap within about 13 min at about 20 tok/s, so it is not a hang. Re-check that `finish_reason="length"` went up and the partials move again. Open question for the paper: runaway outputs only in rederive replays? Check the generation lengths in the results.
- 23:44 IST: the runaway idea was WRONG. finish_reason=length is still 0, and the stalled workers' `lastsnd` timers reset (new requests sent), so their requests complete normally. The long pauses in the partials are rederive replays: a replay rebuilds the whole session (about 50 LLM calls under contention) before the probe's row is written. Rederive llm s3 still at event 7 (no write for 45 min), s4 at event 11; the others at event 15-17/20. 64/80 jsonl. Estimate: the slowest rederive jobs (s3, s4) may run until about 01:30-02:00 IST, then the retry with the 6 never_granted jobs about 1 h: everything about 03:00 IST, about $10.
- 00:17 IST (8 Dec): tier2 attempt 3 FAILED, out of GPU memory again. The real cause of the slowness since 22:20 IST: worker jobs died of OOM (rederive extractive s0, rederive llm s3; their .partial files stayed behind as orphans). run.py then waited for the last running job (s4) with 19 idle workers that still held GPU memory (20 x 1-1.7 GB plus vLLM 26.3 GB = full GPU). It is not a logic bug: each rederive event replays exactly once (48 turns, about 47 LLM calls; checked in the partials). Attempt 4 started 18:47:50 UTC with vLLM 0.60 and PER_SERVER=16, so 9 workers for the 9 jobs left, about 37.5 GB expected. overrides.sh now says 0.55 and PER_SERVER=10, which only attempt 5 would use. Orphan partials are fine: `_run_job` deletes the .partial and starts over, and the LLM cache (written per call, atomic) replays what was done. If attempt 5 also fails, the chain ends (exit 1): then rerun the tier2 stage by hand in tmux (`source /workspace/env.sh; bash scripts/run_paper_grid.sh tier2 2>&1 | tee -a results/tier2.log`), then do the Granite fix.
- 00:41 IST (8 Dec): ROOT CAUSE FOUND. Besides OOM, 4 p5 jobs failed deterministically (same event every time): vLLM 400 "maximum context length is 16384 tokens, prompt contains at least 16385". Reproduced alone in /workspace/debug (log /workspace/debug.log): rederive replay -> _generate -> llm.answer. p5 keeps 6 recent turns verbatim and llm_client sets no max_tokens, so a few long answers (vLLM shows some 1000-2000 tokens) push the prompt over the limit. never_granted llm s4 fails the same way. Fix without changing the experiment: a larger server context (Llama 3.1 supports 128k); prompts and cache keys stay the same, so the jobs stay comparable to the 75 finished ones. Do NOT add max_tokens in the middle of the grid. Attempts 4 and 5 both failed (out of retries; chain exit 1 at 19:11:21 UTC). overrides.sh is now `--max-model-len 65536 --gpu-memory-utilization 0.65`, PER_SERVER=10. tier2 started BY HAND in tmux session `fix` (the `grid` session is gone) at 19:11 UTC; when it ends it appends `manual tier2 exit <code> <date>` to chain.status. 5 jobs left: rederive extractive s0, rederive llm s3/s4, never_granted extractive s0, never_granted llm s4.
- 00:55 IST: all 5 jobs got back to their old failure points with the 64k context; no errors so far. Copy-back now goes by incremental rsync into `~/Desktop/afterimage_pod_results/` (results, data/paraphrases.json, .cache/llm), not into the project; the first sync of results (2.4 GB) started 00:55 IST. The user stops or terminates the pod themselves after everything has run (Claude has no RunPod key on the Mac and must not read the pod's). caffeinate is running on the Mac for 6 h so the checks keep going.
- 01:00 IST (8 Dec): REAL ROOT CAUSE, replaces the 00:41 entry. Three runaway generations (repetition loops at temperature 0, about 15.7k tokens each: 2 LLM summaries and 1 answer) were in the LLM cache; every later prompt of their sessions carried them, hence the 16k+ prompts. Every other cached generation (152k, all models) is at most 6,893 tokens (counted with each model's tokenizer). Fix: `llm_client.MAX_OUTPUT_TOKENS = 8192` (max_tokens on every call; binds on no remaining cache entry, so the 75 finished p5 jobs and all other configs are unchanged); default VLLM_ARGS in scripts/run_paper_grid.sh is now --max-model-len 32768; tests pass (73). Deployed to the pod. Moved (not deleted) to /workspace/quarantine_8dec/: the 3 cache entries plus the 5 affected p5 jobs (rederive extractive s0, rederive llm s3/s4, never_granted extractive s0, never_granted llm s4; two of them had finished with the runaway in their memory). p5 is at 75/80. The 5 reruns are NOT started yet: waiting for the user's go-ahead (start: tmux new-session -d -s fix with the tier2 command in this file). The pod is idle meanwhile.
- 01:30 IST: the 5 reruns (tmux `fix`, started 19:39 UTC, 64k context, 8192 output cap) are all past their old failure points with no errors. 77/80 jsonl. vLLM finished_reason=length = 2: the cap bound on 2 generations (the repetition loops). Paper: say that output is capped at 8192 tokens and how many generations hit the cap (count over all runs from vLLM logs or by length).
- 01:37 IST: healthy. 78/80; the last two (rederive llm s4, never_granted llm s4) at event 17/20, no errors.
- 01:50 IST: tier2 finished (manual tier2 exit 0, 20:14 UTC): p5 80/80, analysed. finish.sh: Granite never_granted seed 2 done (123 s), p9_exactness_models analysed again (Granite rederive agreement 0.871 / 0.995, retained recall -0.008 ns; epoch -0.206; full_user -0.078). p5 results (llm summary, vs never_granted): baseline delta_LM +0.41; epoch and flush 0 leak, retained recall -0.20; full/full_user/full_fine 0 leak, -0.044; rederive 0 leak, -0.004 ns, agreement 0.71 / 0.97. Extractive variant in revocation_exactness.csv.
- 02:20 IST: copy-back verified (see the top of this file). Monitoring stopped. Safe to terminate.
- Paper note: some long-session prompts are above 16k tokens because there is no output cap. Mention it in the method (no max_tokens; server context 64k for p5).

## When the chain has ended: copy back, then terminate

```bash
ssh -i ~/.ssh/id_ed25519 -p 22075 root@194.68.245.76 \
  'cd /workspace/RAGLeakage && tar czf /workspace/afterimage_results.tgz results data/paraphrases.json .cache/llm'
scp -i ~/.ssh/id_ed25519 -P 22075 root@194.68.245.76:/workspace/afterimage_results.tgz ~/Desktop/
tar tzf ~/Desktop/afterimage_results.tgz | wc -l      # must print a number
```

Then terminate the pod (MCP `delete-pod` with id `9xfabowbbmpley`, or the RunPod console) and
confirm with `list-pods` that it is gone. Terminate deletes everything on it, so only after the
tarball is verified on the Mac. If money runs short before the end, stop (not terminate) the pod:
GPU billing ends and files stay.

Do not unpack the tarball over the project: its `.cache/llm` would overwrite the laptop's 4-bit
generations under the same keys. Unpack into a separate folder, copy `results/<config>/` and
`data/paraphrases.json` into the project, and keep the pod's `.cache/llm` in its own folder.

## Results so far (read from the pod's analysis files)

`revocation_exactness.csv`, Llama-3.1-8B fp16, compared with the never-granted cell:

| Defense | p9_exactness (synthetic): delta_LM | agree same / fresh | retained recall | Enron: retained recall |
| --- | --- | --- | --- | --- |
| baseline | +0.66 | 0.23 / 0.44-0.62 | -0.03 / -0.02 | |
| authz_prefilter | +0.18 / +0.20 | 0.23-0.25 | ns | |
| epoch, flush | 0.000 | 0.01 / 0.91-0.94 | -0.33 single, -0.13 role | -0.10 / -0.17 |
| full_user (taint) | 0.000 | 0.07-0.09 / 0.91 | -0.08 / -0.07, refusals +0.03 | +0.007 ns / -0.09 |
| rederive | 0.000 | 0.78-0.80 / 0.995 | -0.001 / +0.014 [0.001, 0.030] | +0.009 / -0.016 ns |

- The main claim replicates on both corpora: every leak-free discard defense over-forgets; rederive
  leaks nothing and loses no retained recall.
- Enron (200 events): baseline LM 0.331, authz_prefilter 0.118, rederive agreement 0.872 / 0.994
  (single), 0.779 / 0.994 (role), taint_spread 0.839.
- `memory_drop_orphans` made recall worse (-0.091 on Enron): the pilot's "memory with holes" claim
  did NOT replicate. Do not claim it.
- Rederive agreement below 1.0 is most likely vLLM batch nondeterminism (concurrent requests
  flip rare tokens).
- Qwen and Granite rows (checked 13:30 UTC). The claim replicates: on both models rederive has
  delta_LM about 0 and retained recall not significant, while epoch and full_user over-forget.
  | Model, defense | agree same / fresh | delta_LM | retained recall | retained refusals |
  | --- | --- | --- | --- | --- |
  | Qwen baseline | 0.02 / 0.44 | +0.357 | +0.013 ns | +0.008 ns |
  | Qwen epoch | 0.09 / 0.81 | -0.008 | -0.140 | +0.264 |
  | Qwen full_user | 0.15 / 0.84 | -0.004 | -0.141 | +0.293 |
  | Qwen rederive | 0.944 / 0.998 | +0.003 | -0.004 ns | +0.003 ns |
  | Granite baseline | 0.01 / 0.44 | +0.340 | -0.007 ns | +0.045 |
  | Granite epoch | 0.01 / 0.78 | -0.004 | -0.214 | +0.204 |
  | Granite full_user | 0.04 / 0.82 | +0.001 ns | -0.090 | +0.185 |
  | Granite rederive | 0.846 / 0.995 | -0.002 | -0.010 ns | -0.002 ns |
  Granite numbers are missing never_granted seed 2; rerun them after the fix described above.

## Next steps after the results are back

1. Merge the results as described above.
2. Add a looser agreement measure to `analyze.py` (same disclosed facts and same refusal status as
   the never-granted cell) so agreement below 1.0 can be explained; report both.
3. Fill the model rows of `tab:exactness` and the slots in `research_paper/RESULTS_TODO.md`
   (section 1b). Rewrite the pending notes in `research_paper/sections/exactness.tex`: remove the
   memory-with-holes claim, explain agreement below 1.0, mention the rederive role recall +0.014.
4. Rewrite the abstract and introduction around exact revocation (`docs/JOURNAL_PLAN.md`).
5. Still needed from the user: the newer 3 Nov LaTeX source of the paper.

## Standing rules

- No Claude co-author or attribution lines in commits or PRs. Commit only when the user asks.
  The GitHub repo is public: do not push before submission.
- Never print the HF token or API keys. Do not read the pod's `RUNPOD_API_KEY` (a safety check
  refused it; do not work around that).
- The user prefers short replies (caveman mode) and has limited Claude usage: check the pod with
  one ssh command, not with long polling.
