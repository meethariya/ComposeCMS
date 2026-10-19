import type { NextConfig } from 'next';
import path from 'node:path';

const nextConfig: NextConfig = {
  experimental: {
    turbopackAdditionalRoots: {
      linkedPackages: {
        path: path.join(__dirname, '../../packages/nextjs'),
      },
    },
  },
};

export default nextConfig;
