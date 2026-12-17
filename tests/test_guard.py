"""Guard invariants against a real Redis (skipped when none is reachable on localhost:6379).

No LLM and no model download: the cache uses a fixed toy embedding.
"""

import time

import pytest

redis = pytest.importorskip("redis")
pytest.importorskip("redisvl")

from guard.core import IAM, Evictor, GuardedCache, reset  # noqa: E402

URL = "redis://localhost:6379"
Q = "what is the q3 budget"


@pytest.fixture
def iam():
    r = redis.Redis.from_url(URL, decode_responses=True)
    try:
        r.ping()
    except redis.ConnectionError:
        pytest.skip("no Redis on localhost:6379")
    reset(r)
    iam = IAM(r)
    iam.load({"u": {"g"}})
    yield iam
    reset(r)


def cache(iam, mode):
    from redisvl.utils.vectorize import CustomTextVectorizer
    vec = CustomTextVectorizer(embed=lambda text: [1.0, 0.5, 0.25, 0.125])
    return GuardedCache(iam, mode, name=f"test_guard_{mode}", redis_url=URL, vectorizer=vec)


def wait(cond, timeout=2.0):
    end = time.monotonic() + timeout
    while not cond() and time.monotonic() < end:
        time.sleep(0.01)
    return cond()


def test_epoch_enforces_without_any_consumer(iam):
    c = cache(iam, "epoch")
    c.put("u", Q, "secret", iam.epoch("u"))
    assert c.get("u", Q) == "secret"
    iam.revoke("u", "g")
    assert c.get("u", Q) is None            # first read after revocation, no event delivered
    assert "g" not in iam.groups("u")


def test_epoch_in_flight_write_after_revoke_is_never_served(iam):
    c = cache(iam, "epoch")
    started = iam.epoch("u")                # request reads the epoch, then the LLM runs...
    iam.revoke("u", "g")                    # ...revocation commits meanwhile...
    c.put("u", Q, "secret", started)        # ...and the request writes with its old epoch
    assert c.get("u", Q) is None


def test_flush_depends_on_delivery(iam):
    c = cache(iam, "flush")
    c.put("u", Q, "secret", iam.epoch("u"))
    iam.revoke("u", "g")
    assert c.get("u", Q) == "secret"        # consumer down: still leaking
    ev = Evictor(iam.r, [c.evict_user]).start()   # consumer comes back, catches up on the stream
    try:
        assert wait(lambda: ev.processed == 1)
        assert c.get("u", Q) is None
    finally:
        ev.stop()


def test_evictor_survives_transient_redis_errors(iam):
    c = cache(iam, "flush")
    ev = Evictor(iam.r, [c.evict_user])
    real, fails = ev.r.xreadgroup, iter([redis.TimeoutError("host slept"), redis.ConnectionError("restart")])

    def flaky(*a, **kw):
        err = next(fails, None)
        if err is not None:
            raise err
        return real(*a, **kw)

    ev.r = type("Flaky", (), {"xreadgroup": staticmethod(flaky), "xack": iam.r.xack})()
    c.put("u", Q, "secret", iam.epoch("u"))
    iam.revoke("u", "g")
    ev.start()
    try:
        assert wait(lambda: ev.processed == 1, timeout=5.0)
        assert ev.alive() and ev.errors == 2
        assert c.get("u", Q) is None
    finally:
        ev.stop()


def test_evictor_redelivers_unacked_events(iam):
    c = cache(iam, "flush")
    Evictor(iam.r, [c.evict_user], name="evictor-1")   # creates the group, never started
    c.put("u", Q, "secret", iam.epoch("u"))
    iam.revoke("u", "g")
    # The consumer receives the event and crashes before XACK.
    iam.r.xreadgroup("evictor", "evictor-1", {"guard:revocations": ">"}, count=1)
    assert iam.r.xpending("guard:revocations", "evictor")["pending"] == 1
    ev = Evictor(iam.r, [c.evict_user], name="evictor-1").start()   # restart: pending first
    try:
        assert wait(lambda: ev.processed == 1)
        assert c.get("u", Q) is None
        assert iam.r.xpending("guard:revocations", "evictor")["pending"] == 0
    finally:
        ev.stop()
