"""
core/ratelimit.py
The process-wide rate-limit store: Redis when REDIS_URL is set, otherwise in memory.
"""
from core.config import settings
from infrastructure.rate_limit import build_rate_store

rate_store = build_rate_store(settings.redis_url)
