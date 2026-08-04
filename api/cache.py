"""
Redis Cache Layer — Credit Risk Intelligence Platform
=======================================================
Provides a production-grade Redis cache with:
  - Prediction result caching (TTL = 5 min)
  - Feature vector caching (TTL = 10 min)
  - Rate-limit token bucket coordination
  - Graceful fallback to in-process LRU when Redis is unavailable
  - Cache hit / miss counter for Prometheus observability
"""
from __future__ import annotations

import functools
import hashlib
import json
import logging
import os
import time
from collections import OrderedDict
from typing import Any, Dict, Optional

logger = logging.getLogger(__name__)

# ─── TTL constants (seconds) ──────────────────────────────────────────────────
PREDICTION_TTL      = int(os.getenv("CACHE_PREDICTION_TTL",  "300"))   # 5 minutes
FEATURE_TTL         = int(os.getenv("CACHE_FEATURE_TTL",     "600"))   # 10 minutes
RATE_LIMIT_WINDOW   = int(os.getenv("RATE_LIMIT_WINDOW_SEC", "60"))    # 1 minute

# ─── Prometheus-style counters (incremented in-process) ───────────────────────
_cache_stats: Dict[str, int] = {"hits": 0, "misses": 0, "errors": 0, "fallback": 0}


def get_cache_stats() -> Dict[str, int]:
    return dict(_cache_stats)


# ─── In-process LRU fallback ─────────────────────────────────────────────────

class _LRUCache:
    """Thread-unsafe LRU cache used when Redis is unavailable."""

    def __init__(self, maxsize: int = 512):
        self._store: OrderedDict[str, tuple[Any, float]] = OrderedDict()
        self._maxsize = maxsize

    def get(self, key: str) -> Optional[Any]:
        if key not in self._store:
            return None
        value, expires_at = self._store[key]
        if expires_at and time.time() > expires_at:
            del self._store[key]
            return None
        self._store.move_to_end(key)
        return value

    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        expires_at = time.time() + ttl if ttl else 0.0
        self._store[key] = (value, expires_at)
        self._store.move_to_end(key)
        if len(self._store) > self._maxsize:
            self._store.popitem(last=False)

    def delete(self, key: str) -> None:
        self._store.pop(key, None)

    def clear(self) -> None:
        self._store.clear()


_lru_fallback = _LRUCache(maxsize=1024)


# ─── Cache Service ────────────────────────────────────────────────────────────

class CacheService:
    """
    Unified cache service wrapping Redis (when available) with LRU fallback.
    
    Usage:
        cache = CacheService()
        cache.set("key", {"score": 720}, ttl=300)
        value = cache.get("key")
    """

    def __init__(self):
        self._redis: Optional[Any] = None
        self._using_redis: bool = False
        self._try_connect()

    def _try_connect(self) -> None:
        redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        try:
            import redis as redis_lib
            client = redis_lib.from_url(redis_url, decode_responses=True, socket_connect_timeout=2)
            client.ping()
            self._redis = client
            self._using_redis = True
            logger.info("Redis cache connected: %s", redis_url.split("@")[-1])
        except Exception as exc:
            _cache_stats["fallback"] += 1
            logger.info(
                "Redis unavailable (%s). Using in-process LRU cache fallback.", exc
            )
            self._using_redis = False

    @property
    def backend(self) -> str:
        return "redis" if self._using_redis else "lru_fallback"

    def get(self, key: str) -> Optional[Any]:
        try:
            if self._using_redis:
                raw = self._redis.get(key)
                if raw is None:
                    _cache_stats["misses"] += 1
                    return None
                _cache_stats["hits"] += 1
                return json.loads(raw)
        except Exception as exc:
            _cache_stats["errors"] += 1
            logger.warning("Redis GET error, falling back to LRU: %s", exc)

        result = _lru_fallback.get(key)
        if result is None:
            _cache_stats["misses"] += 1
        else:
            _cache_stats["hits"] += 1
        return result

    def set(self, key: str, value: Any, ttl: int = 300) -> None:
        serialized = json.dumps(value, default=str)
        try:
            if self._using_redis:
                self._redis.set(key, serialized, ex=ttl)
                return
        except Exception as exc:
            _cache_stats["errors"] += 1
            logger.warning("Redis SET error, falling back to LRU: %s", exc)
        _lru_fallback.set(key, value, ttl=ttl)

    def delete(self, key: str) -> None:
        try:
            if self._using_redis:
                self._redis.delete(key)
                return
        except Exception:
            pass
        _lru_fallback.delete(key)

    def increment_rate_counter(self, client_key: str, window_sec: int = RATE_LIMIT_WINDOW) -> int:
        """
        Increment a rate-limit counter for the given client key.
        Returns the current count within the rolling window.
        Falls back to in-process counting if Redis is unavailable.
        """
        redis_key = f"rl:{client_key}"
        try:
            if self._using_redis:
                count = self._redis.incr(redis_key)
                if count == 1:
                    self._redis.expire(redis_key, window_sec)
                return int(count)
        except Exception as exc:
            logger.warning("Redis rate-limit error: %s", exc)

        # Fallback: use LRU-stored integer counter
        current = _lru_fallback.get(redis_key) or 0
        new_count = current + 1
        _lru_fallback.set(redis_key, new_count, ttl=window_sec)
        return new_count


# ─── Stable prediction cache key ──────────────────────────────────────────────

def make_prediction_cache_key(payload: Dict[str, Any]) -> str:
    """Derive a stable, deterministic cache key from applicant input features."""
    canonical = json.dumps(payload, sort_keys=True, default=str)
    digest = hashlib.sha256(canonical.encode()).hexdigest()[:16]
    return f"pred:{digest}"


# ─── Module-level singleton ───────────────────────────────────────────────────

_cache_service: Optional[CacheService] = None


def get_cache() -> CacheService:
    """Return the module-level CacheService singleton."""
    global _cache_service
    if _cache_service is None:
        _cache_service = CacheService()
    return _cache_service
