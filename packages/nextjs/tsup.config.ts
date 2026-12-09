import { defineConfig } from 'tsup';

export default defineConfig({
  entry: [
    'src/index.ts',
    'src/types/index.ts',
    'src/cli/index.ts',
    'src/client/index.ts',
    'src/components/index.ts',
    'src/proxy/index.ts',
  ],
  format: ['esm'],
  platform: 'node',
  target: 'esnext',
  splitting: false,
  clean: true,
  dts: false,
  outDir: 'dist',
});
