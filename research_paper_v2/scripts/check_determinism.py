#!/usr/bin/env python3
# Usage: python check_determinism.py results/p9_exactness_enron   (run from the repository root)
# Pairs the first warm-up request of each event between the single_doc and role cells of the same
# preset; their inputs are identical by construction, so differing text means nondeterministic serving.
# Section VII-D reports the pairs that were generated afresh on both sides (cached=False/False).
# First warm-up turn of each event (empty memory): same preset, same (seed, event, victim, query),
# single_doc vs role cell. Inputs are identical by construction (same corpus, index, ACLs, no memory).
import json,glob,os,sys,collections,re
d=sys.argv[1]
W=collections.defaultdict(dict)
for f in glob.glob(f"{d}/runs/*.jsonl"):
    cell=os.path.basename(f).rsplit("-",1)[0]
    m=re.search(r"preset=([a-z_]+),revocation_type=(single_doc|role)$",cell)
    if not m: continue
    preset,rt=m.groups(); seen=set()
    for line in open(f):
        r=json.loads(line); g=r["tags"]; t=r["truth"]
        k=(g.get("seed"),g.get("event"))
        if g.get("phase")=="warm" and g.get("who","victim")=="victim" and k not in seen:
            seen.add(k)
            W[(preset,*k,g.get("victim"),t["query"],tuple(t.get("gen_docs") or []))][rt]=(t["response"],t.get("llm_cached"),t.get("memory_turns"))
c=collections.Counter()
for k,v in W.items():
    if len(v)<2: continue
    a,b=v["single_doc"],v["role"]
    c[("same" if a[0]==b[0] else "diff", f"cached={bool(a[1])}/{bool(b[1])}")]+=1
for k in sorted(c): print(k,c[k])
