import assert from 'node:assert/strict';
import { test } from 'node:test';
import configuration from '../vitest.config.ts';

test('the owning runner covers executable examples and smoke implementation per file', () => {
    assert.equal(configuration.test.environment, 'node');
    assert.equal(configuration.test.maxWorkers, 2);
    assert.deepEqual(configuration.test.include, ['tests/**/*.test.ts', 'tests/**/*.test.mjs']);
    assert.deepEqual(configuration.test.coverage.thresholds, {
        perFile: true, statements: 100, branches: 100, functions: 100, lines: 100,
    });
    assert.deepEqual(configuration.test.coverage.include, [
        'src/**', 'examples/*.ts', 'scripts/smoke-package-lib.mjs', 'vitest.config.ts',
    ]);
    assert.deepEqual(configuration.test.coverage.exclude, ['src/**/*.d.ts']);
    assert.deepEqual(configuration.test.coverage.reporter, ['text', 'lcov']);
    assert.equal(configuration.test.coverage.provider, 'v8');
    assert.equal(configuration.test.coverage.reportsDirectory, 'coverage');
});
