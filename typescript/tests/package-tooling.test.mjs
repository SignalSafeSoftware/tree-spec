import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { afterEach, describe, expect, it, vi } from 'vitest';
import { runSmokePackage } from '../scripts/smoke-package-lib.mjs';

vi.mock('node:child_process', () => ({ execFileSync: vi.fn(), spawnSync: vi.fn() }));
const execute = vi.mocked(execFileSync);
const spawn = vi.mocked(spawnSync);
const roots = [];
const required = ['package.json', 'README.md', 'LICENSE', 'dist/index.js', 'dist/index.d.ts'];
let consumer;
function fixture(pkg = {}) {
    const root = fs.mkdtempSync(path.join(os.tmpdir(), 'tree-spec-tooling-'));
    roots.push(root);
    fs.writeFileSync(path.join(root, 'package.json'), JSON.stringify({
        name: '@signalsafe/tree-spec', version: '0.4.7', devDependencies: { typescript: '^7.0.2' }, ...pkg,
    }));
    return root;
}
function respond(_command, args, options) {
    if (args.includes('--pack-destination')) {
        return JSON.stringify([{ filename: 'tree-spec.tgz', files: [...required, 'docs/compatibility.md'].map(p => ({ path: p })) }]);
    }
    if (args.includes('install')) consumer = options.cwd;
    return '';
}
afterEach(() => {
    vi.restoreAllMocks();
    vi.unstubAllEnvs();
    execute.mockReset();
    spawn.mockReset();
    consumer = undefined;
    for (const root of roots.splice(0)) fs.rmSync(root, { recursive: true, force: true });
});
describe('normal packed consumer verification', () => {
    it('uses the actual npm CLI, checks every public export and compiles positive and negative consumers', () => {
        const root = fixture();
        const probes = [];
        execute.mockImplementation((command, args, options) => {
            expect(command).toBe(process.execPath);
            if (args[0] === 'runtime.mjs') probes.push(fs.readFileSync(path.join(options.cwd, args[0]), 'utf8'));
            if (args.includes('tsc')) probes.push(fs.readFileSync(path.join(options.cwd, 'consumer.ts'), 'utf8'));
            return respond(command, args, options);
        });
        spawn.mockImplementation((_command, args, options) => {
            expect(args).toContain('tsc');
            expect(fs.readFileSync(path.join(options.cwd, 'consumer.ts'), 'utf8')).toContain('TreeSpecWire = 1');
            return { status: 2, stdout: 'not assignable to type', stderr: '' };
        });
        runSmokePackage(root);
        expect(probes[0]).toContain('parseTreeSpecWire');
        expect(probes[0]).toContain('assert.deepEqual(parsed.issues, [])');
        expect(probes[1]).toContain('resolveAutomaticPath');
        expect(fs.existsSync(consumer)).toBe(false);
    });
    it('supports the default checkout and both compiler rejection statuses', () => {
        execute.mockImplementation(respond);
        spawn.mockReturnValue({ status: 1, stdout: 'not assignable to type', stderr: '' });
        runSmokePackage();
        expect(fs.existsSync(consumer)).toBe(false);
    });
    it('rejects accidental runtime dependencies and missing npm identity before building', () => {
        const withDependency = fixture({ dependencies: { accidental: '*' } });
        expect(() => runSmokePackage(withDependency)).toThrow('dependency-free');
        for (const npm of ['relative/npm', undefined]) {
            vi.stubEnv('npm_execpath', npm);
            const root = fixture();
            expect(() => runSmokePackage(root)).toThrow('through npm');
        }
        expect(execute).not.toHaveBeenCalled();
    });
    it('cleans the package verification directory when build or consumer verification fails', () => {
        execute.mockImplementation(() => { throw new Error('build failed'); });
        const failedBuild = fixture();
        expect(() => runSmokePackage(failedBuild)).toThrow('build failed');
        execute.mockImplementation(respond);
        for (const result of [{ status: 0, stdout: '' }, { status: null, stdout: '' }, { status: 2, stdout: 'unrelated diagnostic' }]) {
            spawn.mockReturnValue(result);
            const root = fixture();
            expect(() => runSmokePackage(root)).toThrow();
            expect(fs.existsSync(consumer)).toBe(false);
        }
    });
    it('rejects unsafe archive identities, missing exports and unexpected packed files', () => {
        for (const [filename, files] of [
            ['../outside.tgz', required],
            ['tree-spec.tgz', required.filter(p => p !== 'dist/index.d.ts')],
            ['tree-spec.tgz', [...required, 'src/private.ts']],
        ]) {
            execute.mockImplementation((_command, args) => args.includes('--pack-destination')
                ? JSON.stringify([{ filename, files: files.map(p => ({ path: p })) }]) : '');
            const root = fixture();
            expect(() => runSmokePackage(root)).toThrow();
        }
    });
});
