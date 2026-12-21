"""Cache memory simulator supporting LRU and FIFO replacement policies."""

from __future__ import annotations

import csv
from dataclasses import dataclass
from typing import Iterable


VALID_POLICIES = ("LRU", "FIFO")


@dataclass
class CacheLine:
    """Single slot inside the simulated cache."""

    index: int
    valid: bool = False
    address: int | None = None
    value: int = 0
    last_used: int = 0
    inserted_at: int = 0


@dataclass
class CacheAccessResult:
    """Detailed outcome of one cache lookup/update."""

    address: int
    is_write: bool
    hit: bool
    line_index: int
    value: int
    evicted_address: int | None = None


class CacheSimulator:
    """Fully-associative educational cache simulator comparing LRU and FIFO."""

    def __init__(
        self,
        capacity: int = 4,
        policy: str = "LRU",
        cache_time: float = 1.0,
        ram_time: float = 20.0,
    ) -> None:
        if capacity < 1:
            raise ValueError("Cache capacity must be >= 1")
        policy_up = policy.upper()
        if policy_up not in VALID_POLICIES:
            raise ValueError(f"Unsupported cache policy '{policy}' (expected LRU or FIFO)")

        self.capacity = capacity
        self.policy = policy_up
        self.cache_time = float(cache_time)
        self.ram_time = float(ram_time)
        self.lines: list[CacheLine] = []
        self.hits: int = 0
        self.misses: int = 0
        self._tick: int = 0
        self.history: list[CacheAccessResult] = []
        self.reset()

    def reset(self) -> None:
        """Clear cache lines and performance counters."""
        self.lines = [CacheLine(index=i) for i in range(self.capacity)]
        self.hits = 0
        self.misses = 0
        self._tick = 0
        self.history = []

    def configure(self, capacity: int | None = None, policy: str | None = None) -> None:
        """Update capacity and/or policy and reset cache state."""
        if capacity is not None:
            if capacity < 1:
                raise ValueError("Cache capacity must be >= 1")
            self.capacity = capacity
        if policy is not None:
            policy_up = policy.upper()
            if policy_up not in VALID_POLICIES:
                raise ValueError(f"Unsupported cache policy '{policy}'")
            self.policy = policy_up
        self.reset()

    @property
    def total_accesses(self) -> int:
        return self.hits + self.misses

    @property
    def hit_ratio(self) -> float:
        total = self.total_accesses
        return (self.hits / total * 100.0) if total > 0 else 0.0

    @property
    def miss_rate(self) -> float:
        total = self.total_accesses
        return (self.misses / total) if total > 0 else 0.0

    @property
    def amat(self) -> float:
        """Average Memory Access Time: T_cache + MissRate * T_ram."""
        if self.total_accesses == 0:
            return 0.0
        return self.cache_time + self.miss_rate * self.ram_time

    def access(self, address: int, ram: list[int], write_value: int | None = None) -> CacheAccessResult:
        """Perform a read or write-through access through the cache."""
        if not (0 <= address < len(ram)):
            raise IndexError(f"Address {address} out of RAM bounds")

        self._tick += 1
        is_write = write_value is not None

        # Lookup address in valid lines
        for line in self.lines:
            if line.valid and line.address == address:
                self.hits += 1
                line.last_used = self._tick
                if is_write:
                    line.value = write_value
                    ram[address] = write_value
                res = CacheAccessResult(
                    address=address,
                    is_write=is_write,
                    hit=True,
                    line_index=line.index,
                    value=line.value,
                    evicted_address=None,
                )
                self.history.append(res)
                return res

        # Cache MISS
        self.misses += 1
        if is_write:
            ram[address] = write_value
        val = ram[address]

        target_line = next((line for line in self.lines if not line.valid), None)
        evicted: int | None = None
        if target_line is None:
            if self.policy == "LRU":
                target_line = min(self.lines, key=lambda ln: ln.last_used)
            else:  # FIFO
                target_line = min(self.lines, key=lambda ln: ln.inserted_at)
            evicted = target_line.address

        target_line.valid = True
        target_line.address = address
        target_line.value = val
        target_line.last_used = self._tick
        target_line.inserted_at = self._tick

        res = CacheAccessResult(
            address=address,
            is_write=is_write,
            hit=False,
            line_index=target_line.index,
            value=val,
            evicted_address=evicted,
        )
        self.history.append(res)
        return res

    def run_trace(self, addresses: Iterable[int], ram_size: int = 64) -> dict:
        """Run a standalone address trace on a fresh simulated RAM and return metrics."""
        self.reset()
        addr_list = list(addresses)
        max_addr = max(addr_list, default=0)
        ram = [i * 10 for i in range(max(ram_size, max_addr + 1))]
        for addr in addr_list:
            self.access(addr, ram)
        return self.metrics_dict()

    def metrics_dict(self) -> dict:
        return {
            "policy": self.policy,
            "capacity": self.capacity,
            "hits": self.hits,
            "misses": self.misses,
            "total": self.total_accesses,
            "hit_ratio": round(self.hit_ratio, 2),
            "amat": round(self.amat, 2),
        }

    @staticmethod
    def compare_policies(
        addresses: Iterable[int],
        capacities: Iterable[int] = (2, 4, 8),
        cache_time: float = 1.0,
        ram_time: float = 20.0,
    ) -> list[dict]:
        """Compare LRU vs FIFO across multiple cache capacities on the same trace."""
        addr_list = list(addresses)
        results: list[dict] = []
        for cap in capacities:
            lru_sim = CacheSimulator(capacity=cap, policy="LRU", cache_time=cache_time, ram_time=ram_time)
            fifo_sim = CacheSimulator(capacity=cap, policy="FIFO", cache_time=cache_time, ram_time=ram_time)
            lru_m = lru_sim.run_trace(addr_list)
            fifo_m = fifo_sim.run_trace(addr_list)
            results.append(
                {
                    "capacity": cap,
                    "lru_hits": lru_m["hits"],
                    "lru_misses": lru_m["misses"],
                    "lru_hit_ratio": lru_m["hit_ratio"],
                    "lru_amat": lru_m["amat"],
                    "fifo_hits": fifo_m["hits"],
                    "fifo_misses": fifo_m["misses"],
                    "fifo_hit_ratio": fifo_m["hit_ratio"],
                    "fifo_amat": fifo_m["amat"],
                }
            )
        return results

    @staticmethod
    def export_comparison_csv(
        filepath: str,
        addresses: Iterable[int],
        capacities: Iterable[int] = (2, 4, 8),
        cache_time: float = 1.0,
        ram_time: float = 20.0,
    ) -> list[dict]:
        """Run policy comparison and write results to a CSV file."""
        rows = CacheSimulator.compare_policies(
            addresses,
            capacities=capacities,
            cache_time=cache_time,
            ram_time=ram_time,
        )
        fieldnames = [
            "capacity",
            "lru_hits",
            "lru_misses",
            "lru_hit_ratio",
            "lru_amat",
            "fifo_hits",
            "fifo_misses",
            "fifo_hit_ratio",
            "fifo_amat",
        ]
        with open(filepath, "w", newline="", encoding="utf-8-sig") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        return rows
