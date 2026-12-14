import { defineConfig } from "vitest/config";

const configuration = defineConfig({
    test: {
        environment: "node",
        maxWorkers: 2,
        setupFiles: ["tests/setup.mjs"],
        include: ["tests/**/*.test.ts", "tests/**/*.test.mjs"],
        coverage: {
            provider: "v8",
            thresholds: { perFile: true, statements: 100, branches: 100, functions: 100, lines: 100 },
            include: ["src/**", "examples/*.ts", "scripts/smoke-package-lib.mjs", "vitest.config.ts"],
            exclude: ["src/**/*.d.ts"],
            reporter: ["text", "lcov"],
            reportsDirectory: "coverage",
        },
    },
});

export default configuration;
