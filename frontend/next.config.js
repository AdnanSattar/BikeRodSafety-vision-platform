/** @type {import('next').NextConfig} */
const nextConfig = {
  output: 'standalone',
  images: {
    remotePatterns: [
      {
        protocol: process.env.IMAGE_PROTOCOL || 'http',
        hostname: process.env.IMAGE_HOSTNAME || 'localhost',
        port: process.env.IMAGE_PORT || '8000',
        pathname: '/**',
      },
      // Allow backend service name in Docker
      {
        protocol: 'http',
        hostname: 'backend',
        port: '8000',
        pathname: '/**',
      },
    ],
  },
  // Disable x-powered-by header for security
  poweredByHeader: false,
}

module.exports = nextConfig
