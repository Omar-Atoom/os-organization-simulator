// * Resilient API client with automatic retry + deterministic local TS fallback (zero alert() calls)

import { CacheSimulator, type PolicyComparisonRow } from "@/engine/cache";
import { VERIFIED_BENCHMARKS } from "@/engine/projectData";
import { parseJsonSafe, resolveApiBase } from "./apiBase";

export interface BenchmarkApiPayload {
  source: "server" | "local-fallback";
  cacheTime: number;
  ramTime: number;
  rows: PolicyComparisonRow[];
  totalAccesses: number;
}

export async function fetchWithRetry(
  path: string,
  init?: RequestInit,
  retries = 2,
  timeoutMs = 5000
): Promise<Response | null> {
  const url = `${resolveApiBase()}${path}`;
  for (let attempt = 0; attempt <= retries; attempt++) {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), timeoutMs);
    try {
      const res = await fetch(url, {
        ...init,
        signal: controller.signal,
        cache: "no-store",
      });
      clearTimeout(timer);
      if (res.ok) return res;
    } catch {
      clearTimeout(timer);
      if (attempt < retries) {
        await new Promise((r) => setTimeout(r, 350 * (attempt + 1)));
      }
    }
  }
  return null;
}

export async function runBenchmarkComparison(
  trace: number[],
  capacities: number[],
  cacheTime: number,
  ramTime: number
): Promise<BenchmarkApiPayload> {
  const res = await fetchWithRetry(
    "/api/benchmarks",
    {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ trace, capacities, cacheTime, ramTime }),
    },
    1,
    4000
  );

  if (res) {
    const data = await parseJsonSafe<BenchmarkApiPayload>(res);
    if (data && Array.isArray(data.rows)) {
      return { ...data, source: "server" };
    }
  }

  // * Deterministic local TypeScript engine fallback (offline / cold-start safe)
  return {
    source: "local-fallback",
    cacheTime,
    ramTime,
    rows: CacheSimulator.comparePolicies(trace, capacities, cacheTime, ramTime),
    totalAccesses: trace.length,
  };
}

export async function loadPresetBenchmarks() {
  const res = await fetchWithRetry("/api/benchmarks", { method: "GET" }, 1, 3500);
  if (res) {
    const data = await parseJsonSafe<typeof VERIFIED_BENCHMARKS & { source: string }>(res);
    if (data && data.traceA) {
      return data;
    }
  }
  return { ...VERIFIED_BENCHMARKS, source: "local-fallback" };
}
