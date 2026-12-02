import pytest

from infrastructure.rate_limit import InMemoryRateStore, ResilientRateStore, build_rate_store


class Clock:
    def __init__(self):
        self.now = 1000.0

    def __call__(self):
        return self.now


def test_hits_are_allowed_up_to_the_limit_then_refused_without_being_recorded():
    store = InMemoryRateStore(clock=Clock())
    assert [store.try_hit("k", 3, 60) for _ in range(5)] == [True, True, True, False, False]
    assert store.count("k", 60) == 3                      # refused hits are not counted


def test_the_window_slides():
    clock = Clock()
    store = InMemoryRateStore(clock=clock)
    for _ in range(3):
        store.try_hit("k", 3, 60)
    clock.now += 59
    assert store.try_hit("k", 3, 60) is False
    clock.now += 2
    assert store.try_hit("k", 3, 60) is True


def test_keys_are_independent_and_clear_resets_one_key():
    store = InMemoryRateStore(clock=Clock())
    store.add("a", 60)
    store.add("a", 60)
    store.add("b", 60)
    assert (store.count("a", 60), store.count("b", 60)) == (2, 1)
    store.clear("a")
    assert (store.count("a", 60), store.count("b", 60)) == (0, 1)
    store.clear("never-seen")


class Flaky:
    """A primary store that fails on demand and records what it was asked to do."""

    def __init__(self):
        self.fail, self.calls, self.inner = False, [], InMemoryRateStore()

    def __getattr__(self, name):
        def call(*args):
            self.calls.append(name)
            if self.fail:
                raise ConnectionError("redis down")
            return getattr(self.inner, name)(*args)
        return call


def test_resilient_store_uses_the_primary_while_it_works():
    primary, local, clock = Flaky(), InMemoryRateStore(), Clock()
    store = ResilientRateStore(primary, local, clock=clock)
    assert store.try_hit("k", 1, 60) is True and store.try_hit("k", 1, 60) is False
    assert local.count("k", 60) == 0


def test_resilient_store_falls_back_when_the_primary_fails_and_retries_later():
    primary, local, clock = Flaky(), InMemoryRateStore(), Clock()
    store = ResilientRateStore(primary, local, retry_after=5, clock=clock)
    primary.fail = True
    assert store.try_hit("k", 1, 60) is True              # answered by the local store
    assert store.try_hit("k", 1, 60) is False             # ... which keeps counting
    calls_during_outage = len(primary.calls)
    store.try_hit("k", 1, 60)
    assert len(primary.calls) == calls_during_outage      # the broken primary is not hammered within retry_after
    primary.fail = False
    clock.now += 6
    assert store.try_hit("other", 1, 60) is True and primary.calls[-1] == "try_hit"


def test_clear_also_wipes_counters_recorded_while_the_primary_was_down():
    primary, local, clock = Flaky(), InMemoryRateStore(), Clock()
    store = ResilientRateStore(primary, local, clock=clock)
    primary.fail = True
    store.add("login:1.2.3.4", 60)
    primary.fail = False
    clock.now += 10
    store.clear("login:1.2.3.4")
    assert local.count("login:1.2.3.4", 60) == 0


def test_without_a_redis_url_the_store_is_in_memory():
    assert isinstance(build_rate_store(""), InMemoryRateStore)
    assert isinstance(build_rate_store("   "), InMemoryRateStore)
    assert isinstance(build_rate_store(None), InMemoryRateStore)


def test_with_a_redis_url_the_store_is_resilient_and_survives_an_unreachable_server():
    store = build_rate_store("redis://127.0.0.1:1/0")      # nothing listens on port 1
    assert isinstance(store, ResilientRateStore)
    assert store.try_hit("k", 2, 60) is True and store.try_hit("k", 2, 60) is True and store.try_hit("k", 2, 60) is False
