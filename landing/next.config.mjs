/** @type {import('next').NextConfig} */
const nextConfig = {
  // Google tag gateway serves the container at /metrics/ and needs the trailing slash preserved.
  skipTrailingSlashRedirect: true,
  typescript: {
    ignoreBuildErrors: true,
  },
  images: {
    unoptimized: true,
  },
  async redirects() {
    return [
      {
        source: '/:path*',
        has: [{ type: 'host', value: 'getbuylo.com' }],
        destination: 'https://www.getbuylo.com/:path*',
        permanent: true,
      },
    ]
  },
  async rewrites() {
    return [
      // Instructions an AI agent follows to install BuyLo; served by the backend.
      {
        source: '/agent-setup/prompt.md',
        destination: 'https://mcp.getbuylo.com/agent-setup/prompt.md',
      },
    ]
  },
  async headers() {
    return [
      {
        source: '/:path*',
        headers: [
          { key: 'X-Content-Type-Options', value: 'nosniff' },
          { key: 'Referrer-Policy', value: 'strict-origin-when-cross-origin' },
          { key: 'Strict-Transport-Security', value: 'max-age=63072000' },
          { key: 'Permissions-Policy', value: 'camera=(), microphone=(), geolocation=()' },
        ],
      },
    ]
  },
}

export default nextConfig
