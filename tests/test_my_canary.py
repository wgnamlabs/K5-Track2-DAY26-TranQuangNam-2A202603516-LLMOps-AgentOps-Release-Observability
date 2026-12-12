from lab.canary import StickyRouter


def test_ramp_keeps_open_session_assignments(monkeypatch):
    router = StickyRouter()
    buckets = {"open-stable": 10, "open-canary": 2, "new-canary-25": 10, "new-canary-50": 40}
    bucket_calls = []

    def bucket(session_id):
        bucket_calls.append(session_id)
        return buckets[session_id]

    monkeypatch.setattr(router, "bucket", bucket)
    router.set_percent(5)
    assert router.assign("open-stable") == "stable"
    assert router.assign("open-canary") == "canary"

    router.set_percent(25)
    assert router.assign("open-stable") == "stable"
    assert router.assign("new-canary-25") == "canary"
    router.set_percent(50)
    assert router.assign("open-stable") == "stable"
    assert router.assign("open-canary") == "canary"
    assert router.assign("new-canary-50") == "canary"
    assert bucket_calls == ["open-stable", "open-canary", "new-canary-25", "new-canary-50"]


def test_abort_keeps_canaries_until_each_session_ends():
    router = StickyRouter()
    assert router.assign("stable-before-ramp") == "stable"
    router.set_percent(100)
    for session in ("canary-z", "canary-a"):
        assert router.assign(session) == "canary"

    assert router.abort() == ["canary-a", "canary-z"]
    assert router.canary_percent == 0
    router.set_percent(100)
    assert router.assign("new-after-abort") == "stable"
    assert router.assign("stable-before-ramp") == "stable"
    assert router.assign("canary-a") == "canary"
    router.end_session("canary-a")
    assert router.assign("canary-a") == "stable"
    assert router.abort() == ["canary-z"]
