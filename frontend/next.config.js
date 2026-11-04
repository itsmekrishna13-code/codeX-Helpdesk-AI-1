const fs = require("fs");
const path = require("path");

/** @type {import('next').NextConfig} */
const api = (process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000").replace(/\/$/, "");
const isDev = process.env.NODE_ENV !== "production";

// Real-name branding is only bundled when NEXT_PUBLIC_BRAND=college AND the brand-college folder exists.
const useCollege =
  process.env.NEXT_PUBLIC_BRAND === "college" && fs.existsSync(path.join(__dirname, "brand-college", "index.ts"));
const brandModule = useCollege ? "./brand-college/index.ts" : "./brand-college-stub.ts";

// Security headers (frontend checklist: "next.config.js me security headers")
const csp = [
  "default-src 'self'",
  `script-src 'self' 'unsafe-inline'${isDev ? " 'unsafe-eval'" : ""}`,
  "style-src 'self' 'unsafe-inline'",
  "img-src 'self' data: blob: https://images.pexels.com",
  "font-src 'self' data:",
  `connect-src 'self' ${api}${isDev ? " ws:" : ""}`,
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'self'",
  "frame-ancestors 'none'",
].join("; ");

module.exports = {
  images: {
    remotePatterns: [{ protocol: "https", hostname: "images.pexels.com" }],
  },
  reactStrictMode: true,
  poweredByHeader: false,
  turbopack: {
    root: __dirname, // this folder is the project root even if a lockfile exists higher up
    resolveAlias: { "brand-college-module": brandModule },
  },
  webpack(config) {
    config.resolve.alias["brand-college-module"] = path.join(__dirname, brandModule);
    return config;
  },
  async headers() {
    return [
      {
        source: "/(.*)",
        headers: [
          { key: "Content-Security-Policy", value: csp },
          { key: "X-Content-Type-Options", value: "nosniff" },
          { key: "X-Frame-Options", value: "DENY" },
          { key: "Referrer-Policy", value: "strict-origin-when-cross-origin" },
          { key: "Permissions-Policy", value: "camera=(), geolocation=(), microphone=(self)" },
          { key: "Strict-Transport-Security", value: "max-age=63072000; includeSubDomains" },
        ],
      },
    ];
  },
};
