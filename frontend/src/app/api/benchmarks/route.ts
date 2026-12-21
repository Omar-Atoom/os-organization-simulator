import { NextRequest, NextResponse } from "next/server";
import { CacheSimulator } from "@/engine/cache";
import { VERIFIED_BENCHMARKS } from "@/engine/projectData";

// * Same-Origin Cache Benchmark API (GET verified baselines / POST custom traces)
export async function GET() {
  return NextResponse.json(
    {
      source: "server",
      ...VERIFIED_BENCHMARKS,
    },
    {
      status: 200,
      headers: { "Cache-Control": "no-store" },
    }
  );
}

export async function POST(req: NextRequest) {
  try {
    const body = (await req.json()) as {
      trace?: unknown;
      capacities?: unknown;
      cacheTime?: unknown;
      ramTime?: unknown;
    };

    const trace = Array.isArray(body.trace)
      ? body.trace.map((x) => Number(x)).filter((n) => Number.isInteger(n) && n >= 0 && n < 256)
      : [];
    if (trace.length === 0 || trace.length > 1000) {
      return NextResponse.json(
        { error: "Trace must contain between 1 and 1000 integer addresses (0..255)." },
        { status: 400 }
      );
    }

    const capacities = Array.isArray(body.capacities)
      ? body.capacities.map((c) => Number(c)).filter((n) => Number.isInteger(n) && n >= 1 && n <= 32)
      : [2, 4, 8];
    const cacheTime = typeof body.cacheTime === "number" && body.cacheTime > 0 ? body.cacheTime : 1.0;
    const ramTime = typeof body.ramTime === "number" && body.ramTime > 0 ? body.ramTime : 20.0;

    const rows = CacheSimulator.comparePolicies(
      trace,
      capacities.length ? capacities : [2, 4, 8],
      cacheTime,
      ramTime
    );

    return NextResponse.json(
      {
        source: "server",
        cacheTime,
        ramTime,
        rows,
        totalAccesses: trace.length,
      },
      { status: 200, headers: { "Cache-Control": "no-store" } }
    );
  } catch {
    return NextResponse.json({ error: "Invalid JSON payload." }, { status: 400 });
  }
}
