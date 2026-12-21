import { NextResponse } from "next/server";

// * Ultra-fast ping endpoint for UptimeRobot & ServerWakeupBanner (GET + HEAD)
export async function GET() {
  return NextResponse.json(
    { pong: true, t: Date.now() },
    {
      status: 200,
      headers: {
        "Cache-Control": "no-store, no-cache, must-revalidate",
        Pragma: "no-cache",
      },
    }
  );
}

export async function HEAD() {
  return new NextResponse(null, {
    status: 200,
    headers: {
      "Cache-Control": "no-store, no-cache, must-revalidate",
      Pragma: "no-cache",
    },
  });
}
