"""
RedisRateStore against a real, throw-away redis-server on a free port (skipped when redis-server is not installed).
The developer's own Redis is never touched.
"""
import shutil
import socket
import subprocess
import threading
import time

import pytest

redis = pytest.importorskip("redis")

from infrastructure.rate_limit import RedisRateStore, ResilientRateStore, InMemoryRateStore  # noqa: E402


@pytest.fixture(scope="module")
def redis_url():
    binary = shutil.which("redis-server")
    if not binary:
        pytest.skip("redis-server not installed")
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen([binary, "--port", str(port), "--save", "", "--appendonly", "no", "--bind", "127.0.0.1"],
                            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    client = redis.Redis(port=port)
    for _ in range(50):
        try:
            client.ping()
            break
        except Exception:
            time.sleep(0.1)
    else:
        proc.kill()
        pytest.skip("could not start a temporary redis-server")
    yield f"redis://127.0.0.1:{port}/0"
    proc.terminate()
    proc.wait(timeout=5)


@pytest.fixture()
def store(redis_url):
    client = redis.Redis.from_url(redis_url)
    client.flushdb()
    return RedisRateStore(client)


def test_limit_is_enforced(store):
    assert [store.try_hit("k", 3, 60) for _ in range(5)] == [True, True, True, False, False]
    assert store.count("k", 60) == 3


def test_window_expires_by_the_server_clock(store):
    assert store.try_hit("k", 1, 1) is True and store.try_hit("k", 1, 1) is False
    time.sleep(1.2)
    assert store.try_hit("k", 1, 1) is True


def test_add_count_and_clear(store):
    for _ in range(4):
        store.add("login:ip", 60)
    assert store.count("login:ip", 60) == 4
    store.clear("login:ip")
    assert store.count("login:ip", 60) == 0


def test_the_limit_holds_under_concurrent_requests(store):
    allowed = []

    def worker():
        allowed.append(store.try_hit("burst", 10, 60))

    threads = [threading.Thread(target=worker) for _ in range(60)]
    [t.start() for t in threads]
    [t.join() for t in threads]
    assert sum(allowed) == 10                              # atomic: exactly the limit gets through


def test_two_workers_share_one_counter(redis_url):
    a = RedisRateStore(redis.Redis.from_url(redis_url))
    b = RedisRateStore(redis.Redis.from_url(redis_url))
    a.clear("shared")
    assert a.try_hit("shared", 2, 60) and b.try_hit("shared", 2, 60)
    assert a.try_hit("shared", 2, 60) is False and b.try_hit("shared", 2, 60) is False


def test_keys_are_namespaced_so_other_applications_are_untouched(redis_url):
    client = redis.Redis.from_url(redis_url)
    client.flushdb()
    client.set("someone-elses-key", "keep")
    RedisRateStore(client).try_hit("k", 1, 60)
    assert client.get("someone-elses-key") == b"keep" and all(k.startswith(b"karivio:rl:") or k == b"someone-elses-key" for k in client.keys("*"))
    RedisRateStore(client).clear("k")
    assert client.keys("*") == [b"someone-elses-key"]


def test_resilient_store_switches_to_local_when_redis_stops_and_back_when_it_returns(redis_url):
    client = redis.Redis.from_url(redis_url, socket_timeout=0.3, socket_connect_timeout=0.3)
    clock = [0.0]
    store = ResilientRateStore(RedisRateStore(client), InMemoryRateStore(), retry_after=1, clock=lambda: clock[0])
    client.flushdb()
    assert store.try_hit("r", 1, 60) is True
    # simulate an outage by pointing the primary at a dead port
    dead = RedisRateStore(redis.Redis(port=1, socket_timeout=0.2, socket_connect_timeout=0.2))
    store._primary = dead
    assert store.try_hit("r2", 1, 60) is True and store.try_hit("r2", 1, 60) is False     # local fallback counts
    store._primary = RedisRateStore(client)
    clock[0] += 2
    assert store.try_hit("r3", 1, 60) is True and client.zcard("karivio:rl:r3") == 1       # back on Redis
