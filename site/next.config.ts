import type { NextConfig } from "next";

// Fully static: every page and the scan data are served from Vercel's CDN.
const config: NextConfig = { output: "export", trailingSlash: true, images: { unoptimized: true } };
export default config;
