import type { NextConfig } from 'next';
import path from 'node:path';

const nextConfig: NextConfig = {
  images: {
    remotePatterns: [new URL('https://res.cloudinary.com/**')],
  },
  experimental: {
    turbopackAdditionalRoots: {
      linkedPackages: {
        path: path.join(__dirname, '../../packages/nextjs'),
      },
    },
  },
};

export default nextConfig;
