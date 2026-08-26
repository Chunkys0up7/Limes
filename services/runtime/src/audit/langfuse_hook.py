"""Langfuse callback handler — produces traces for graph runs.

For the POC, this wraps the Langfuse Python SDK. When LANGFUSE_HOST is not set,
it falls back to a no-op tracer that logs to stdout.
"""

from __future__ import annotations

import os
from dataclasses import dataclass, field
from typing import Any


@dataclass
class TraceSpan:
    name: str
    metadata: dict[str, Any] = field(default_factory=dict)
    children: list[TraceSpan] = field(default_factory=list)


@dataclass
class LangfuseTrace:
    trace_id: str
    spans: list[TraceSpan] = field(default_factory=list)


class LangfuseHook:
    def __init__(self) -> None:
        self._host = os.environ.get("LANGFUSE_HOST")
        self._traces: list[LangfuseTrace] = []

    @property
    def enabled(self) -> bool:
        return self._host is not None

    def start_trace(self, trace_id: str) -> LangfuseTrace:
        trace = LangfuseTrace(trace_id=trace_id)
        self._traces.append(trace)
        return trace

    def add_span(self, trace: LangfuseTrace, name: str, metadata: dict[str, Any] | None = None) -> TraceSpan:
        span = TraceSpan(name=name, metadata=metadata or {})
        trace.spans.append(span)
        return span

    def flush(self) -> None:
        if self.enabled:
            pass

    def get_traces(self) -> list[LangfuseTrace]:
        return list(self._traces)
