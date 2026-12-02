"""
infrastructure/rate_limit.py
Sliding-window counters behind one small interface, so login throttling and endpoint rate limits
can be shared by every worker process.

* InMemoryRateStore: per process (default; fine for a single worker, lost on restart).
* RedisRateStore: shared; one sorted set per key, updated atomically by a Lua script that uses the
  Redis server clock, so workers on different machines agree on "now".
* ResilientRateStore: uses Redis, and falls back to the local store while Redis is unreachable, so an
  outage degrades limiting to per-process instead of locking every user out (or letting everyone in).
"""
import logging
import threading
import time
import uuid
from typing import Callable, Dict, List, Optional

log = logging.getLogger(__name__)


class InMemoryRateStore:
    def __init__(self, clock: Callable[[], float] = time.time):
        self._hits: Dict[str, List[float]] = {}
        self._lock = threading.Lock()
        self._clock = clock

    def _live(self, key: str, window_sec: int) -> List[float]:
        now = self._clock()
        live = [t for t in self._hits.get(key, []) if now - t < window_sec]
        self._hits[key] = live
        return live

    def try_hit(self, key: str, limit: int, window_sec: int) -> bool:
        """Record a hit unless `limit` hits already happened inside the window. Returns False when limited."""
        with self._lock:
            live = self._live(key, window_sec)
            if len(live) >= limit:
                return False
            live.append(self._clock())
            return True

    def count(self, key: str, window_sec: int) -> int:
        with self._lock:
            return len(self._live(key, window_sec))

    def add(self, key: str, window_sec: int) -> None:
        with self._lock:
            self._live(key, window_sec).append(self._clock())

    def clear(self, key: str) -> None:
        with self._lock:
            self._hits.pop(key, None)


_TRY_HIT = """
local t = redis.call('TIME')
local now = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)
local window = tonumber(ARGV[2]) * 1000
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - window)
if redis.call('ZCARD', KEYS[1]) >= tonumber(ARGV[1]) then return 0 end
redis.call('ZADD', KEYS[1], now, ARGV[3])
redis.call('PEXPIRE', KEYS[1], window)
return 1
"""
_COUNT = """
local t = redis.call('TIME')
local now = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - tonumber(ARGV[1]) * 1000)
return redis.call('ZCARD', KEYS[1])
"""
_ADD = """
local t = redis.call('TIME')
local now = tonumber(t[1]) * 1000 + math.floor(tonumber(t[2]) / 1000)
local window = tonumber(ARGV[1]) * 1000
redis.call('ZREMRANGEBYSCORE', KEYS[1], 0, now - window)
redis.call('ZADD', KEYS[1], now, ARGV[2])
redis.call('PEXPIRE', KEYS[1], window)
return 1
"""


class RedisRateStore:
    def __init__(self, client, prefix: str = "karivio:rl:"):
        self._client, self._prefix = client, prefix
        self._try_hit = client.register_script(_TRY_HIT)
        self._count = client.register_script(_COUNT)
        self._add = client.register_script(_ADD)

    def _key(self, key: str) -> str:
        return f"{self._prefix}{key}"

    def try_hit(self, key: str, limit: int, window_sec: int) -> bool:
        return bool(self._try_hit(keys=[self._key(key)], args=[limit, window_sec, uuid.uuid4().hex]))

    def count(self, key: str, window_sec: int) -> int:
        return int(self._count(keys=[self._key(key)], args=[window_sec]))

    def add(self, key: str, window_sec: int) -> None:
        self._add(keys=[self._key(key)], args=[window_sec, uuid.uuid4().hex])

    def clear(self, key: str) -> None:
        self._client.delete(self._key(key))


class ResilientRateStore:
    """Prefer `primary`; while it is failing, use `fallback` and retry the primary after `retry_after` seconds."""

    def __init__(self, primary, fallback, retry_after: float = 5.0, clock: Callable[[], float] = time.monotonic):
        self._primary, self._fallback, self._retry_after, self._clock = primary, fallback, retry_after, clock
        self._down_until = 0.0

    def _call(self, name: str, *args):
        if self._clock() >= self._down_until:
            try:
                return getattr(self._primary, name)(*args)
            except Exception as exc:
                self._down_until = self._clock() + self._retry_after
                log.warning("rate-limit store unavailable (%s); using the local fallback for %.0fs", type(exc).__name__, self._retry_after)
        return getattr(self._fallback, name)(*args)

    def try_hit(self, key: str, limit: int, window_sec: int) -> bool:
        return self._call("try_hit", key, limit, window_sec)

    def count(self, key: str, window_sec: int) -> int:
        return self._call("count", key, window_sec)

    def add(self, key: str, window_sec: int) -> None:
        self._call("add", key, window_sec)

    def clear(self, key: str) -> None:
        self._call("clear", key)
        self._fallback.clear(key)      # drop any local counters recorded during an outage


def build_rate_store(redis_url: Optional[str]):
    """Redis-backed (with local fallback) when `redis_url` is set, otherwise in-memory."""
    local = InMemoryRateStore()
    if not (redis_url or "").strip():
        return local
    import redis
    client = redis.Redis.from_url(redis_url.strip(), socket_connect_timeout=0.5, socket_timeout=0.5, decode_responses=False)
    return ResilientRateStore(RedisRateStore(client), local)
