"""A small, thread-safe in-memory statistics collector."""

from __future__ import annotations

from collections import Counter
from contextlib import contextmanager
from threading import RLock
from time import perf_counter
from typing import Iterator


class StatsCollector:
	"""Collect counters, numeric values, and elapsed-time measurements."""

	def __init__(self) -> None:
		self._lock = RLock()
		self._counters: Counter[str] = Counter()
		self._values: dict[str, float] = {}
		self._timings: dict[str, dict[str, float | int]] = {}

	def increment(self, name: str, amount: int | float = 1) -> None:
		"""Add ``amount`` to a named counter."""
		with self._lock:
			self._counters[name] += amount

	def set_value(self, name: str, value: int | float) -> None:
		"""Set a named numeric value (a gauge)."""
		with self._lock:
			self._values[name] = float(value)

	def observe(self, name: str, value: int | float) -> None:
		"""Record a numeric observation, tracking count, sum, min, and max."""
		value = float(value)
		with self._lock:
			stats = self._timings.setdefault(
				name, {"count": 0, "total": 0.0, "min": value, "max": value}
			)
			stats["count"] = int(stats["count"]) + 1
			stats["total"] = float(stats["total"]) + value
			stats["min"] = min(float(stats["min"]), value)
			stats["max"] = max(float(stats["max"]), value)

	@contextmanager
	def timer(self, name: str) -> Iterator[None]:
		"""Measure a block's duration in seconds and record it as an observation."""
		started = perf_counter()
		try:
			yield
		finally:
			self.observe(name, perf_counter() - started)

	def snapshot(self) -> dict[str, object]:
		"""Return a detached snapshot of all collected statistics."""
		with self._lock:
			timings = {}
			for name, stats in self._timings.items():
				item = dict(stats)
				count = int(stats["count"])
				item["average"] = float(stats["total"]) / count if count else 0.0
				timings[name] = item
			return {
				"counters": dict(self._counters),
				"values": dict(self._values),
				"observations": timings,
			}

	def reset(self) -> None:
		"""Clear all collected statistics."""
		with self._lock:
			self._counters.clear()
			self._values.clear()
			self._timings.clear()
