import { NextResponse } from "next/server";

// * Lightweight no-DB keep-alive endpoint for Render & UptimeRobot (GET + HEAD)
function makeResponse() {
  return NextResponse.json(
    {
      status: "ok",
      service: "os-organization-simulator",
      uptimeSeconds: Math.round(process.uptime()),
      timestamp: new Date().toISOString(),
    },
    {
      status: 200,
      headers: {
        "Cache-Control": "no-store, no-cache, must-revalidate",
        Pragma: "no-cache",
      },
    }
  );
}

export async function GET() {
  return makeResponse();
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
