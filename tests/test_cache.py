"""
Cache Layer Unit Tests — Credit Risk Intelligence Platform
============================================================
Tests the CacheService LRU fallback (no Redis required),
prediction cache key stability, and rate-limit counter logic.
"""
from __future__ import annotations

import json
import time
import pytest

from api.cache import (
    CacheService,
    _LRUCache,
    make_prediction_cache_key,
    get_cache,
    get_cache_stats,
    _cache_stats,
)


# ─── LRU cache tests ──────────────────────────────────────────────────────────

class TestLRUCache:
    def test_basic_set_get(self):
        cache = _LRUCache()
        cache.set("k1", {"score": 720}, ttl=60)
        result = cache.get("k1")
        assert result == {"score": 720}

    def test_miss_returns_none(self):
        cache = _LRUCache()
        assert cache.get("nonexistent") is None

    def test_ttl_expiry(self):
        cache = _LRUCache()
        cache.set("expire_key", "value", ttl=1)
        time.sleep(1.1)
        assert cache.get("expire_key") is None

    def test_maxsize_eviction(self):
        cache = _LRUCache(maxsize=3)
        for i in range(5):
            cache.set(f"key_{i}", i, ttl=60)
        # Oldest keys should have been evicted
        assert cache.get("key_0") is None
        assert cache.get("key_1") is None
        assert cache.get("key_4") is not None

    def test_delete(self):
        cache = _LRUCache()
        cache.set("to_delete", "data", ttl=60)
        cache.delete("to_delete")
        assert cache.get("to_delete") is None

    def test_clear(self):
        cache = _LRUCache()
        cache.set("a", 1, ttl=60)
        cache.set("b", 2, ttl=60)
        cache.clear()
        assert cache.get("a") is None
        assert cache.get("b") is None


# ─── CacheService (LRU fallback) tests ───────────────────────────────────────

class TestCacheServiceFallback:
    """Tests CacheService behaviour when Redis is unavailable (LRU fallback)."""

    def setup_method(self):
        from api.cache import _lru_fallback
        _lru_fallback.clear()

    def test_set_and_get_string(self):
        svc = CacheService.__new__(CacheService)
        svc._redis = None
        svc._using_redis = False
        svc.set("test_str", "hello", ttl=30)
        assert svc.get("test_str") == "hello"

    def test_set_and_get_dict(self):
        svc = CacheService.__new__(CacheService)
        svc._redis = None
        svc._using_redis = False
        payload = {"credit_score": 720, "decision": "APPROVE"}
        svc.set("test_dict", payload, ttl=60)
        result = svc.get("test_dict")
        assert result == payload

    def test_miss_increments_counter(self):
        svc = CacheService.__new__(CacheService)
        svc._redis = None
        svc._using_redis = False
        before = _cache_stats["misses"]
        svc.get("definitely_not_here")
        assert _cache_stats["misses"] > before

    def test_backend_property_fallback(self):
        svc = CacheService.__new__(CacheService)
        svc._redis = None
        svc._using_redis = False
        assert svc.backend == "lru_fallback"

    def test_rate_limit_counter_increments(self):
        svc = CacheService.__new__(CacheService)
        svc._redis = None
        svc._using_redis = False
        from api.cache import _lru_fallback
        _lru_fallback.delete("rl:test_client")
        c1 = svc.increment_rate_counter("test_client", window_sec=60)
        c2 = svc.increment_rate_counter("test_client", window_sec=60)
        c3 = svc.increment_rate_counter("test_client", window_sec=60)
        assert c1 == 1
        assert c2 == 2
        assert c3 == 3


# ─── Prediction cache key tests ───────────────────────────────────────────────

class TestPredictionCacheKey:
    def test_stable_key_same_payload(self):
        payload = {"applicant_id": "A1", "credit_amount": 15000.0, "age": 35}
        k1 = make_prediction_cache_key(payload)
        k2 = make_prediction_cache_key(payload)
        assert k1 == k2

    def test_different_payloads_different_keys(self):
        k1 = make_prediction_cache_key({"applicant_id": "A1", "credit_amount": 15000.0})
        k2 = make_prediction_cache_key({"applicant_id": "A2", "credit_amount": 25000.0})
        assert k1 != k2

    def test_key_is_deterministic_regardless_of_dict_order(self):
        p1 = {"a": 1, "b": 2, "c": 3}
        p2 = {"c": 3, "a": 1, "b": 2}
        assert make_prediction_cache_key(p1) == make_prediction_cache_key(p2)

    def test_key_has_prefix(self):
        key = make_prediction_cache_key({"x": 1})
        assert key.startswith("pred:")


# ─── Metrics module tests ─────────────────────────────────────────────────────

class TestMetricsModule:
    def test_generate_metrics_text_returns_string(self):
        from api.metrics import generate_metrics_text
        text = generate_metrics_text()
        assert isinstance(text, str)
        assert "credit_risk_api_requests_total" in text

    def test_record_request_updates_counter(self):
        from api.metrics import record_request, _api_requests
        before = sum(_api_requests._val.values())
        record_request("GET", "/health", 200, 0.001)
        after = sum(_api_requests._val.values())
        assert after > before

    def test_record_prediction_updates_histogram(self):
        from api.metrics import record_prediction, _prediction_latency
        record_prediction(0.004)
        assert sum(_prediction_latency._count.values()) > 0
