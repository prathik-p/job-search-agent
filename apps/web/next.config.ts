import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Produces a small self-contained server for the prod Docker image
  output: "standalone",
};

export default nextConfig;
