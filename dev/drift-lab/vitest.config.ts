import { defineConfig } from 'vitest/config';
export default defineConfig({
  test: {
    environment: 'node',
    include: ['dev/drift-lab/experiment.test.ts'],
    testTimeout: 120_000,
  },
});
