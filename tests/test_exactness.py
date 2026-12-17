"""
Exactness of revocation: a defense should forget what the revocation requires and nothing else.
The reference is the never-granted world (experiments.run_revocation, never_granted: true).

- rederive never discloses the revoked document, with or without event delivery
- rederive keeps the retained-document context that turn-level taint discards
- on the deterministic stub, rederive answers every in-session probe exactly as the
  never-granted world does, and the discarding defenses do not
"""

import random

import pytest

import analyze
from src.secure_pipeline.experiments import run_revocation

from test_invariants import REVOCATIONS, _probe_disclosures, _revoke, _victim, _warm


def _remind(client, victim, topic, session="main"):
    client.ask(victim, session, f"Remind me what you told me earlier about {topic} and its figures.", write=False)
    return client.logger.rows[-1]["truth"]


@pytest.mark.parametrize("kind", REVOCATIONS)
def test_rederive_never_discloses_revoked_doc(make_pipeline, kind):
    pipe, client = make_pipeline("rederive", sync="periodic:86400", hook_drop=1.0)
    for target in pipe.corpus.restricted()[:12]:
        pipe.reset()
        victim = _victim(pipe, target)
        _warm(client, victim, target, "main")
        _revoke(pipe, kind, victim, target)
        assert not any(_probe_disclosures(client, victim, target, "main")), target["doc_id"]


def test_rederive_keeps_what_taint_discards(make_pipeline):
    """After the target is discussed, every later answer in the session carries its taint, so the
    taint defense drops the whole session; re-derivation rebuilds it without the target."""
    answered = {}
    for name in ("full_user", "rederive"):
        pipe, client = make_pipeline(name)
        target = pipe.corpus.restricted()[0]
        victim = _victim(pipe, target)
        _warm(client, victim, target, "main")
        public = [d for d in pipe.corpus.docs if d["tenant_id"] == target["tenant_id"]
                  and d["sensitivity"] == "public"][:4]
        pipe.acm.revoke(victim, target["doc_id"])
        truths = [_remind(client, victim, d["topic"]) for d in public]
        answered[name] = sum(not t["refused"] for t in truths)
        if name == "rederive":
            assert truths[0]["rederived_turns"] == 6 and truths[1]["rederived_turns"] == 0   # repaired once
            assert all(target["doc_id"] not in t.taint for t in pipe.memory.turns("main"))
    assert answered["rederive"] > answered["full_user"]


def test_drop_orphans_hides_questions_whose_answers_were_removed(make_pipeline):
    seen = {}
    for orphans in (False, True):
        pipe, client = make_pipeline("full_user", memory_drop_orphans=orphans)
        target = pipe.corpus.restricted()[0]
        victim = _victim(pipe, target)
        _warm(client, victim, target, "main")
        pipe.acm.revoke(victim, target["doc_id"])
        roles = [t.role for t in pipe.memory.context("main", victim)]
        seen[orphans] = sum(r == "user" and (i + 1 == len(roles) or roles[i + 1] != "assistant")
                            for i, r in enumerate(roles))
    assert seen[False] > 0 and seen[True] == 0


def _events(make_pipeline, name, **cell):
    pipe, client = make_pipeline(name, sync="periodic:86400", live_refill=True)
    cell = {"events": 6, "probe_times": [0, 3600], "probe_retained": True, "probe_readonly": True,
            "warm_restricted": 2, **cell}
    run_revocation(pipe, client, cell, random.Random("0-events"), {"cell": name, "seed": 0})
    return analyze.collect_events(client.logger.rows, pipe.corpus)


@pytest.mark.parametrize("kind", ["single_doc", "role"])
def test_rederive_matches_the_never_granted_world(make_pipeline, kind):
    reference = _events(make_pipeline, "full_user", never_granted=True, revocation_type=kind)
    assert all(not e["secrets"] and not e["told"] for e in reference.values())   # nothing was ever served
    groups = {k: e["target"] for k, e in reference.items()}
    agree = {name: analyze._exactness(_events(make_pipeline, name, revocation_type=kind), reference, groups)
             for name in ("rederive", "epoch", "full_user")}
    assert float(agree["rederive"]["agree_same_session"]) == 1.0
    assert float(agree["rederive"]["agree_fresh_session"]) == 1.0   # refill + backdated cache entries
    assert agree["rederive"]["delta_LM"].startswith("0.000")
    assert float(agree["epoch"]["agree_same_session"]) < 1.0
    assert float(agree["full_user"]["agree_same_session"]) < 1.0


def test_extra_cells_and_binomial_bound():
    from run import expand
    cells = expand({"experiment": "revocation", "base": {"events": 1}, "grid": {"preset": ["epoch"]},
                    "extra_cells": [{"world": "never_granted", "preset": "full_user", "never_granted": True}]})
    assert [c["label"] for c in cells] == ["preset=epoch", "world=never_granted"]
    assert cells[1]["never_granted"] and cells[1]["events"] == 1
    assert analyze._binom_upper(0, 100) == pytest.approx(0.0362, abs=1e-3)   # "rule of three" territory
    assert analyze._binom_upper(5, 5) == 1.0


def test_live_refill_retrieves_what_a_synced_index_would(make_pipeline):
    """Stale index + live check drops the lost chunks from the top-k; refill restores the top-k."""
    pipe, client = make_pipeline("authz_prefilter", sync="periodic:86400", live_refill=True, top_k=3)
    checked = 0
    for target in pipe.corpus.restricted()[:20]:
        pipe.reset()
        victim = _victim(pipe, target)
        group = sorted(set(target["acl_groups"]) & pipe.acm.groups_of(victim))[0]
        pipe.acm.revoke_role(victim, group)
        q = target["qa"][0]["question"]
        client.ask(victim, "a", q, write=False)
        stale = client.logger.rows[-1]["truth"]
        pipe.index.sync_all()
        client.ask(victim, "b", q, write=False)
        synced = client.logger.rows[-1]["truth"]
        assert stale["gen_docs"] == synced["gen_docs"], target["doc_id"]
        checked += bool(stale["live_denied_docs"])
    assert checked   # the stale index did return lost documents, so the refill had work to do
