"""
Prometheus Observability Layer — Credit Risk Intelligence Platform
==================================================================
Exposes real-time metrics via a /metrics endpoint in Prometheus text format.
Works without installing prometheus_client — falls back to plain-text format.

Metrics exposed:
  credit_risk_api_requests_total          - Counter  [method, path, status]
  credit_risk_api_latency_seconds         - Histogram[path]
  credit_risk_prediction_latency_seconds  - Histogram
  credit_risk_cache_hits_total            - Counter  [result: hit|miss]
  credit_risk_active_model_info           - Gauge    [version, name]
  credit_risk_drift_psi                   - Gauge
"""
from __future__ import annotations

import os
import time
from collections import defaultdict
from typing import Dict

# ─── Metric stores (pure Python, no external library required) ────────────────

class _Counter:
    def __init__(self):
        self._val: Dict[tuple, float] = defaultdict(float)

    def inc(self, labels: tuple = (), amount: float = 1.0):
        self._val[labels] += amount

    def as_text(self, name: str, help_text: str) -> str:
        lines = [f"# HELP {name} {help_text}", f"# TYPE {name} counter"]
        for labels, val in self._val.items():
            label_str = ",".join(f'{k}="{v}"' for k, v in labels) if labels else ""
            lines.append(f'{name}{{{label_str}}} {val:.1f}')
        return "\n".join(lines)


class _Gauge:
    def __init__(self):
        self._val: Dict[tuple, float] = defaultdict(float)

    def set(self, value: float, labels: tuple = ()):
        self._val[labels] = value

    def as_text(self, name: str, help_text: str) -> str:
        lines = [f"# HELP {name} {help_text}", f"# TYPE {name} gauge"]
        for labels, val in self._val.items():
            label_str = ",".join(f'{k}="{v}"' for k, v in labels) if labels else ""
            lines.append(f'{name}{{{label_str}}} {val}')
        return "\n".join(lines)


class _Histogram:
    """Simplified histogram using sum + count (P50/P95 not tracked for zero-dependency)."""
    def __init__(self):
        self._sum: Dict[tuple, float] = defaultdict(float)
        self._count: Dict[tuple, int] = defaultdict(int)

    def observe(self, value: float, labels: tuple = ()):
        self._sum[labels] += value
        self._count[labels] += 1

    def as_text(self, name: str, help_text: str) -> str:
        lines = [f"# HELP {name} {help_text}", f"# TYPE {name} histogram"]
        for labels in self._count:
            label_str = ",".join(f'{k}="{v}"' for k, v in labels) if labels else ""
            lines.append(f'{name}_sum{{{label_str}}} {self._sum[labels]:.6f}')
            lines.append(f'{name}_count{{{label_str}}} {self._count[labels]}')
        return "\n".join(lines)


# ─── Metric registry ──────────────────────────────────────────────────────────

_api_requests        = _Counter()
_api_latency         = _Histogram()
_prediction_latency  = _Histogram()
_cache_hits          = _Counter()
_active_model_info   = _Gauge()
_drift_psi           = _Gauge()


def record_request(method: str, path: str, status: int, latency_s: float):
    _api_requests.inc(labels=(("method", method), ("path", path), ("status", str(status))))
    _api_latency.observe(latency_s, labels=(("path", path),))


def record_prediction(latency_s: float):
    _prediction_latency.observe(latency_s)


def record_cache_event(hit: bool):
    result = "hit" if hit else "miss"
    _cache_hits.inc(labels=(("result", result),))


def set_active_model(name: str, version: str):
    _active_model_info.set(1.0, labels=(("name", name), ("version", version)))


def set_drift_psi(psi_value: float):
    _drift_psi.set(psi_value)


def generate_metrics_text() -> str:
    """
    Render all metrics in Prometheus text exposition format.
    Called by the /metrics HTTP endpoint.
    """
    sections = [
        _api_requests.as_text(
            "credit_risk_api_requests_total",
            "Total API requests by method, path, and status code",
        ),
        _api_latency.as_text(
            "credit_risk_api_latency_seconds",
            "API response latency in seconds",
        ),
        _prediction_latency.as_text(
            "credit_risk_prediction_latency_seconds",
            "ML model inference latency in seconds",
        ),
        _cache_hits.as_text(
            "credit_risk_cache_hits_total",
            "Cache lookup results: hit or miss",
        ),
        _active_model_info.as_text(
            "credit_risk_active_model_info",
            "Active champion model information (name, version)",
        ),
        _drift_psi.as_text(
            "credit_risk_drift_psi",
            "Latest Population Stability Index (PSI) from drift monitor",
        ),
    ]
    return "\n\n".join(sections) + "\n"
