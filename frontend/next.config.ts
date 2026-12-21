import type { NextConfig } from "next";

// * Next.js configuration: Same-Origin /health & /ping rewrites + unoptimized images for Render free tier
const nextConfig: NextConfig = {
  images: {
    unoptimized: true,
  },
  async rewrites() {
    return [
      { source: "/health", destination: "/api/health" },
      { source: "/ping", destination: "/api/ping" },
    ];
  },
  async headers() {
    return [
      {
        source: "/(health|ping|api/health|api/ping)",
        headers: [
          { key: "Cache-Control", value: "no-store, no-cache, must-revalidate" },
          { key: "Pragma", value: "no-cache" },
        ],
      },
    ];
  },
};

export default nextConfig;
