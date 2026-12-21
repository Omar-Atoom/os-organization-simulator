import tempfile
import unittest
from pathlib import Path

from core.cache import CacheSimulator


class TestCacheSimulator(unittest.TestCase):
    def test_lru_vs_fifo_exact_counts(self) -> None:
        trace = [10, 11, 12, 13, 10, 11, 14, 10, 11, 15, 10, 11]

        lru = CacheSimulator(capacity=4, policy="LRU", cache_time=1.0, ram_time=20.0)
        lru_res = lru.run_trace(trace)
        self.assertEqual(lru_res["hits"], 6)
        self.assertEqual(lru_res["misses"], 6)
        self.assertEqual(lru_res["hit_ratio"], 50.0)
        self.assertEqual(lru_res["amat"], 11.0)

        fifo = CacheSimulator(capacity=4, policy="FIFO", cache_time=1.0, ram_time=20.0)
        fifo_res = fifo.run_trace(trace)
        self.assertEqual(fifo_res["hits"], 4)
        self.assertEqual(fifo_res["misses"], 8)
        self.assertAlmostEqual(fifo_res["hit_ratio"], 33.33, places=2)

        self.assertGreater(lru_res["hit_ratio"], fifo_res["hit_ratio"])

    def test_write_through_updates_ram_and_cache(self) -> None:
        ram = [0] * 16
        cache = CacheSimulator(capacity=2, policy="LRU")
        r1 = cache.access(4, ram, write_value=77)
        self.assertFalse(r1.hit)
        self.assertEqual(ram[4], 77)

        r2 = cache.access(4, ram, write_value=None)
        self.assertTrue(r2.hit)
        self.assertEqual(r2.value, 77)

    def test_export_csv(self) -> None:
        trace = [1, 2, 3, 1, 2, 4, 1, 2]
        with tempfile.TemporaryDirectory() as tmp:
            out = Path(tmp) / "cmp.csv"
            rows = CacheSimulator.export_comparison_csv(str(out), trace, capacities=(2, 4))
            self.assertEqual(len(rows), 2)
            text = out.read_text(encoding="utf-8-sig")
            self.assertIn("lru_hit_ratio", text)
            self.assertIn("fifo_hit_ratio", text)

    def test_amat_equation_compare_policies_and_bounds(self) -> None:
        # 4 accesses: [1, 1, 2, 1] with capacity 2 -> 2 misses (1, 2), 2 hits (1, 1)
        # miss_rate = 0.5 -> AMAT = 1.0 + 0.5 * 20.0 = 11.0
        cache = CacheSimulator(capacity=2, policy="LRU", cache_time=1.0, ram_time=20.0)
        res = cache.run_trace([1, 1, 2, 1])
        self.assertEqual(res["hits"], 2)
        self.assertEqual(res["misses"], 2)
        self.assertAlmostEqual(res["amat"], 11.0, places=2)

        rows = CacheSimulator.compare_policies([10, 11, 12, 13, 10, 11, 14, 10, 11, 15, 10, 11], capacities=(2, 4, 8))
        self.assertEqual([r["capacity"] for r in rows], [2, 4, 8])

        with self.assertRaises(IndexError):
            cache.access(99, [0] * 16)


if __name__ == "__main__":
    unittest.main()
