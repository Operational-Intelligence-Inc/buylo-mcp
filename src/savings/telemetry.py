from __future__ import annotations

from dataclasses import dataclass, field
from time import perf_counter


@dataclass
class Metrics:
    counters: dict[str, int] = field(default_factory=dict)

    def increment(self, name: str, *, status: str = "ok") -> None:
        key = f"{name}:{status}"
        self.counters[key] = self.counters.get(key, 0) + 1


class Timer:
    def __init__(self) -> None:
        self.started = perf_counter()

    def ms(self) -> float:
        return (perf_counter() - self.started) * 1000


metrics = Metrics()
