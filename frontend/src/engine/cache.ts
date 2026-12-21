// * =========================================================================
// * Cache Memory Simulator (LRU vs FIFO, Write-Through, AMAT) — core/cache.py
// * محاكي الذاكرة المخبئية ومقارنة سياستي الاستبدال وحساب متوسط زمن الوصول
// * =========================================================================

export type CachePolicy = "LRU" | "FIFO";

export interface CacheLine {
  index: number;
  valid: boolean;
  address: number | null;
  value: number;
  lastUsed: number;
  insertedAt: number;
}

export interface CacheAccessResult {
  address: number;
  isWrite: boolean;
  hit: boolean;
  lineIndex: number;
  value: number;
  evictedAddress: number | null;
}

export interface CacheMetrics {
  policy: CachePolicy;
  capacity: number;
  hits: number;
  misses: number;
  total: number;
  hit_ratio: number;
  amat: number;
}

export interface PolicyComparisonRow {
  capacity: number;
  lru_hits: number;
  lru_misses: number;
  lru_hit_ratio: number;
  lru_amat: number;
  fifo_hits: number;
  fifo_misses: number;
  fifo_hit_ratio: number;
  fifo_amat: number;
}

function round2(n: number): number {
  return Math.round((n + Number.EPSILON) * 100) / 100;
}

export class CacheSimulator {
  capacity: number;
  policy: CachePolicy;
  cacheTime: number;
  ramTime: number;
  lines: CacheLine[] = [];
  hits = 0;
  misses = 0;
  private tick = 0;
  history: CacheAccessResult[] = [];

  constructor(capacity = 4, policy: CachePolicy = "LRU", cacheTime = 1.0, ramTime = 20.0) {
    if (capacity < 1) throw new Error("Cache capacity must be >= 1");
    this.capacity = capacity;
    this.policy = policy;
    this.cacheTime = cacheTime;
    this.ramTime = ramTime;
    this.reset();
  }

  reset(): void {
    this.lines = Array.from({ length: this.capacity }, (_, i) => ({
      index: i,
      valid: false,
      address: null,
      value: 0,
      lastUsed: 0,
      insertedAt: 0,
    }));
    this.hits = 0;
    this.misses = 0;
    this.tick = 0;
    this.history = [];
  }

  configure(opts: {
    capacity?: number;
    policy?: CachePolicy;
    cacheTime?: number;
    ramTime?: number;
    preserveReset?: boolean;
  }): void {
    let shouldReset = !opts.preserveReset;
    if (opts.capacity !== undefined) {
      if (opts.capacity < 1) throw new Error("Cache capacity must be >= 1");
      if (opts.capacity !== this.capacity) shouldReset = true;
      this.capacity = opts.capacity;
    }
    if (opts.policy !== undefined) {
      this.policy = opts.policy;
    }
    if (opts.cacheTime !== undefined) {
      this.cacheTime = opts.cacheTime;
    }
    if (opts.ramTime !== undefined) {
      this.ramTime = opts.ramTime;
    }
    if (shouldReset) {
      this.reset();
    }
  }

  get totalAccesses(): number {
    return this.hits + this.misses;
  }

  get hitRatio(): number {
    const total = this.totalAccesses;
    return total > 0 ? (this.hits / total) * 100.0 : 0.0;
  }

  get missRate(): number {
    const total = this.totalAccesses;
    return total > 0 ? this.misses / total : 0.0;
  }

  get amat(): number {
    if (this.totalAccesses === 0) return 0.0;
    return this.cacheTime + this.missRate * this.ramTime;
  }

  access(address: number, ram: number[], writeValue?: number): CacheAccessResult {
    if (address < 0 || address >= ram.length) {
      throw new Error(`Address ${address} out of RAM bounds`);
    }

    this.tick += 1;
    const isWrite = writeValue !== undefined;

    for (const line of this.lines) {
      if (line.valid && line.address === address) {
        this.hits += 1;
        line.lastUsed = this.tick;
        if (isWrite) {
          line.value = writeValue;
          ram[address] = writeValue; // * Write-Through policy
        }
        const res: CacheAccessResult = {
          address,
          isWrite,
          hit: true,
          lineIndex: line.index,
          value: line.value,
          evictedAddress: null,
        };
        this.history.push(res);
        return res;
      }
    }

    // * Cache MISS
    this.misses += 1;
    if (isWrite) {
      ram[address] = writeValue;
    }
    const val = ram[address];

    let targetLine = this.lines.find((ln) => !ln.valid);
    let evicted: number | null = null;
    if (!targetLine) {
      targetLine = this.lines[0];
      for (let i = 1; i < this.lines.length; i++) {
        const candidate = this.lines[i];
        if (this.policy === "LRU") {
          if (candidate.lastUsed < targetLine.lastUsed) targetLine = candidate;
        } else {
          if (candidate.insertedAt < targetLine.insertedAt) targetLine = candidate;
        }
      }
      evicted = targetLine.address;
    }

    targetLine.valid = true;
    targetLine.address = address;
    targetLine.value = val;
    targetLine.lastUsed = this.tick;
    targetLine.insertedAt = this.tick;

    const res: CacheAccessResult = {
      address,
      isWrite,
      hit: false,
      lineIndex: targetLine.index,
      value: val,
      evictedAddress: evicted,
    };
    this.history.push(res);
    return res;
  }

  runTrace(addresses: number[], ramSize = 64): CacheMetrics {
    this.reset();
    const maxAddr = addresses.length > 0 ? Math.max(...addresses) : 0;
    const len = Math.max(ramSize, maxAddr + 1);
    const ram = Array.from({ length: len }, (_, i) => i * 10);
    for (const addr of addresses) {
      this.access(addr, ram);
    }
    return this.metricsDict();
  }

  metricsDict(): CacheMetrics {
    return {
      policy: this.policy,
      capacity: this.capacity,
      hits: this.hits,
      misses: this.misses,
      total: this.totalAccesses,
      hit_ratio: round2(this.hitRatio),
      amat: round2(this.amat),
    };
  }

  static comparePolicies(
    addresses: number[],
    capacities: number[] = [2, 4, 8],
    cacheTime = 1.0,
    ramTime = 20.0
  ): PolicyComparisonRow[] {
    return capacities.map((cap) => {
      const lru = new CacheSimulator(cap, "LRU", cacheTime, ramTime);
      const fifo = new CacheSimulator(cap, "FIFO", cacheTime, ramTime);
      const lruM = lru.runTrace(addresses);
      const fifoM = fifo.runTrace(addresses);
      return {
        capacity: cap,
        lru_hits: lruM.hits,
        lru_misses: lruM.misses,
        lru_hit_ratio: lruM.hit_ratio,
        lru_amat: lruM.amat,
        fifo_hits: fifoM.hits,
        fifo_misses: fifoM.misses,
        fifo_hit_ratio: fifoM.hit_ratio,
        fifo_amat: fifoM.amat,
      };
    });
  }
}
