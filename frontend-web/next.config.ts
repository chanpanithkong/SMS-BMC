import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  async rewrites() {
    const target = process.env.INTERNAL_API_URL || "http://backend:8000";
    return [
      { source: "/api/v1/:path*", destination: `${target}/api/v1/:path*` },
      { source: "/health/:path*", destination: `${target}/health/:path*` },
    ];
  },
};

export default nextConfig;
