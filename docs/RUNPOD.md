# Running the GPU grid on RunPod

One RTX 4090 runs tier 1 (the exactness runs on three models) and tier 2 (reclassification, lost
hooks, long sessions). Estimate, from the measured number and size of prompts: about 7 to 11 hours
including setup, about $3 to $8 at $0.35 to $0.70 per hour. The GPU throughput is an assumption;
the first hour of `[run]` lines gives the real figure.

Everything below was rehearsed on the laptop with a stand-in server (all three modes, every
config, two events per cell). What the rehearsal cannot check: the CUDA driver of the rented
machine, the Hugging Face licence, and the real throughput. Steps 4.4 and 1.3 check the first two
before any long download.

## 1. Before renting (free)

1. Hugging Face: open https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct, accept the
   licence, and wait for "You have been granted access" (minutes to hours). Qwen2.5-7B and
   Granite-3.3-8B need no approval.
2. Hugging Face, Settings, Access Tokens: create a token of type **Read**. Copy it.
3. Check the token can download Llama (on the Mac; prints 200 when access is granted, 403 or 401
   when not):
   ```bash
   curl -s -o /dev/null -w "%{http_code}\n" -H "Authorization: Bearer hf_YOURTOKEN" \
     https://huggingface.co/meta-llama/Llama-3.1-8B-Instruct/resolve/main/config.json
   ```
   Do not rent the pod until this prints 200.
4. SSH key (on the Mac):
   ```bash
   ls ~/.ssh/id_ed25519.pub || ssh-keygen -t ed25519      # press Enter at every question
   cat ~/.ssh/id_ed25519.pub | pbcopy
   ```
   RunPod, Settings, SSH Public Keys: paste, Save.
5. The project tarball is `~/Desktop/afterimage_pod.tgz` (about 9 MB). It has no `.env`, no API
   keys, no results and no generation cache.

## 2. Rent the pod

1. RunPod, Pods, **Deploy**.
2. Choose **Community Cloud**, GPU **RTX 4090**, GPU count **1**.
3. In the machine list pick one with **at least 16 vCPU** and **at least 48 GB RAM**. If there is a
   CUDA version filter, choose **12.8 or newer**.
4. Template: **RunPod Pytorch** (any 2.x). Click **Edit Template**:
   - Container Disk: **60 GB**
   - Volume Disk: **100 GB**, mount path `/workspace`
   - Keep TCP port 22 exposed (the template does this).
5. Pricing: **On-Demand**. Not Spot: a Spot pod can be taken away mid-run.
6. Deploy. Wait until the pod shows Running.
7. **Connect**, then copy the line under "SSH over exposed TCP". It looks like
   `ssh root@203.0.113.7 -p 12345 -i ~/.ssh/id_ed25519`. The IP and port are used below as `IP`
   and `PORT`. (The other SSH option, through ssh.runpod.io, cannot copy files.)

## 3. Copy the project up (Mac terminal)

```bash
scp -P PORT -i ~/.ssh/id_ed25519 ~/Desktop/afterimage_pod.tgz root@IP:/workspace/
ssh root@IP -p PORT -i ~/.ssh/id_ed25519
```

## 4. Set up the pod (about 20 minutes)

All of this is in the SSH session on the pod.

4.1 Unpack and install tools:
```bash
cd /workspace && tar xzf afterimage_pod.tgz && cd RAGLeakage && mkdir -p results
apt-get update -qq && apt-get install -y -qq tmux
curl -LsSf https://astral.sh/uv/install.sh | sh
```

4.2 Write the environment file (put your token in place of `hf_YOURTOKEN`):
```bash
cat > /workspace/env.sh <<'EOF'
source $HOME/.local/bin/env
export HF_HOME=/workspace/hf HF_TOKEN=hf_YOURTOKEN
export PER_SERVER=16
cd /workspace/RAGLeakage
EOF
source /workspace/env.sh
```

4.3 Install the project and vLLM (about 10 minutes):
```bash
uv sync
uv tool install --python 3.12 vllm
```

4.4 Check the GPU works with vLLM's PyTorch. **The last line must end in `True`.**
```bash
nvidia-smi
~/.local/share/uv/tools/vllm/bin/python -c "import torch; print(torch.__version__, torch.version.cuda, torch.cuda.is_available())"
```
If it prints `False` or a driver error, the machine's driver is too old: terminate the pod
(it has cost a few cents) and rent another one with a newer CUDA version.

4.5 Smoke test (about 3 minutes, no GPU):
```bash
.venv/bin/python run.py --config configs/paper/p0_smoke.yaml && .venv/bin/python analyze.py results/p0_smoke | tail -3
.venv/bin/python -m pytest -q --ignore tests/test_guard.py | tail -2
```
The tests must end with `passed`. (`test_guard.py` needs a Redis server and is not part of the
paper runs.) If anything fails, stop here and send the output.

## 5. Start the runs

```bash
tmux new -s grid
```
Inside tmux, paste this whole block. It runs tier 1 (core, then the three models) and then tier 2,
one after the other, and stops at the first failure:
```bash
source /workspace/env.sh
set -o pipefail
bash scripts/run_paper_grid.sh core 2>&1 | tee -a results/core.log \
 && MODEL_CONFIGS=p9_exactness_models bash scripts/run_paper_grid.sh models 2>&1 | tee -a results/models.log \
 && bash scripts/run_paper_grid.sh tier2 2>&1 | tee -a results/tier2.log \
 && echo ALL DONE
```

- Leave tmux without stopping it: `Ctrl-b`, then `d`. You can close the laptop; the pod keeps
  running.
- Come back: `ssh root@IP -p PORT -i ~/.ssh/id_ed25519`, then `tmux attach -t grid`.

What should happen, in order:

1. Llama downloads (about 16 GB) and vLLM starts. The line `[grid] serving llama3.1:8b on 1
   server(s), 16 workers` means the server answered a test request in the testbed's format.
2. The paraphrase bank: `[paraphrase] 5928 questions ...`, then
   `... 0 questions still missing`.
3. `[run] 1/75 ...` lines for `p9_exactness_enron`, then `p9_exactness`.
4. In `models`: Llama again (from the generation cache, fast), then Qwen2.5-7B, then
   Granite-3.3-8B, each with its own download.
   At the end of `models`, `OPENAI_API_KEY is not set` tracebacks and `analysis of
   p8_models_hosted failed` are expected: that optional hosted-model run needs a key we do not
   use. The chain carries on.
5. In `tier2`: `p4_lossy_hooks`, `p4_reclassify`, `p5_long_session`.
6. `ALL DONE`.

## 6. Check the speed after about an hour

```bash
grep -h "^\[run\] [0-9]" results/*.log | tail -5
nvidia-smi --query-gpu=utilization.gpu,memory.used --format=csv
```
Send these lines. Each line gives seconds per job; with 16 jobs at a time, 75 jobs at 600 s each
take about 47 minutes. If the projected total is over 25 hours, stop (`Ctrl-c` in tmux), keep what
is done, and we cut the grid.

## 7. Copy the results back, then delete the pod

On the pod:
```bash
cd /workspace/RAGLeakage
tar czf /workspace/afterimage_results.tgz results data/paraphrases.json .cache/llm
ls -lh /workspace/afterimage_results.tgz
```
On the Mac:
```bash
scp -P PORT -i ~/.ssh/id_ed25519 root@IP:/workspace/afterimage_results.tgz ~/Desktop/
tar tzf ~/Desktop/afterimage_results.tgz | wc -l          # must print a number, not an error
```
Only then, in RunPod: the pod's menu, **Terminate**. Stop is not enough: a stopped pod still pays
for its disk. Terminate deletes everything on it.

Do not unpack the results into the project yourself: `.cache/llm` holds generations under the same
keys as the laptop's 4-bit ones and would overwrite them. Leave the tarball on the Desktop and
merge it with Claude.

Optional safety copy: after `core` finishes (step 5, item 3 done), run the two commands of this
step once. On Community Cloud the volume lives on the rented machine; if the machine disappears,
so do its files.

## If something goes wrong

| Symptom | Cause | What to do |
| --- | --- | --- |
| SSH drops | Network | Reconnect, `tmux attach -t grid`. The runs did not stop. |
| `[grid] vLLM 0 for llama3.1:8b died` | Licence, token or driver | `tail -30 results/vllm_llama3.1_8b_0.log`. 401/403: check step 1.3. CUDA error: new pod. |
| `rejects the testbed's message format` | Chat template | That model is skipped; the others run. Send the log. |
| `paraphrase bank incomplete` | Model replies not JSON | Run the block of step 5 again; it retries with new instructions. |
| Out of memory in a vLLM log | KV cache | `export VLLM_ARGS="--max-model-len 4096"`, then the block of step 5 again. |
| Pod lost | Host gone | New pod, steps 3 to 5. Finished jobs that were copied back are kept. |

Every run skips the jobs whose output files exist, so running the block of step 5 again after any
stop continues where it stopped and loses at most the jobs in progress.
