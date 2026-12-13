import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const REQUIRED_EXPORTS = [
    'TREESPEC_WIRE_VERSION', 'lintTreeSpecWire', 'lintTreeSpecGraph',
    'parseTreeSpecWire', 'compileTreeSpec', 'validateAuthoringDocument',
];
const REQUIRED_MEMBERS = ['package.json', 'README.md', 'LICENSE', 'dist/index.js', 'dist/index.d.ts'];

/** Verify TreeSpec through its normal dependency-free artifact and public root. */
export function runSmokePackage() {
    const root = fileURLToPath(new URL('../', import.meta.url));
    const pkg = JSON.parse(fs.readFileSync(path.join(root, 'package.json'), 'utf8'));
    assert.equal(pkg.dependencies, undefined, 'TreeSpec runtime must remain dependency-free');
    const npmCli = process.env.npm_execpath;
    assert.ok(npmCli && path.isAbsolute(npmCli), 'Run package verification through npm');
    const temporary = fs.mkdtempSync(path.join(os.tmpdir(), 'tree-spec-smoke-'));
    const npm = (args, cwd = root) => execFileSync(process.execPath, [npmCli, ...args], {
        cwd, stdio: 'inherit',
    });
    try {
        npm(['run', 'build']);
        const [packed] = JSON.parse(execFileSync(process.execPath, [npmCli,
            'pack', '--ignore-scripts', '--json', '--pack-destination', temporary,
        ], { cwd: root, encoding: 'utf8' }));
        assert.equal(path.basename(packed.filename), packed.filename);
        const members = packed.files.map(file => file.path);
        for (const required of REQUIRED_MEMBERS) {
            assert.ok(members.includes(required), `Missing ${required}`);
        }
        assert.ok(members.every(name =>
            ['package.json', 'README.md', 'LICENSE'].includes(name)
            || name.startsWith('dist/') || name.startsWith('docs/')),
        'Unexpected packed member');

        const consumer = path.join(temporary, 'consumer');
        fs.mkdirSync(consumer);
        fs.writeFileSync(path.join(consumer, 'package.json'), JSON.stringify({
            name: 'tree-spec-consumer', private: true, type: 'module',
            dependencies: { [pkg.name]: `file:${path.join(temporary, packed.filename)}` },
            devDependencies: { typescript: pkg.devDependencies.typescript },
        }, null, 2));
        npm(['install', '--ignore-scripts', '--no-fund', '--no-audit'], consumer);

        const runtime = [
            'import assert from "node:assert/strict";',
            `import * as api from ${JSON.stringify(pkg.name)};`,
        ];
        for (const name of REQUIRED_EXPORTS) {
            runtime.push(`assert.notEqual(api[${JSON.stringify(name)}], undefined);`);
        }
        runtime.push(`
const parsed = api.parseTreeSpecWire({
    start_node: 's',
    nodes: {s: {type: 'prompt', prompt: 'Choose', choices: [{id: 'done', label: 'Done'}]}},
    transitions: [{from: ['s', 'done'], to: 'END', outcome: 'safe'}],
});
assert.ok(parsed.value);
assert.deepEqual(parsed.issues, []);
`);
        fs.writeFileSync(path.join(consumer, 'runtime.mjs'), runtime.join('\n'));
        execFileSync(process.execPath, ['runtime.mjs'], { cwd: consumer, stdio: 'inherit' });

        const usage = `
import {
    parseTreeSpecWire, lintTreeSpecGraph, compileTreeSpec, decompileTreeSpec,
    validateAuthoringDocument, resolveResponseChoice, resolveAutomaticPath,
} from ${JSON.stringify(pkg.name)};
import type {TreeSpecWire, TreeSpecIssue} from ${JSON.stringify(pkg.name)};
const wire: TreeSpecWire = {
    start_node: 's',
    nodes: {s: {type: 'prompt', prompt: 'Choose', choices: [{id: 'done', label: 'Done'}]}},
    transitions: [{from: ['s', 'done'], to: 'END', outcome: 'safe'}],
};
const parsed = parseTreeSpecWire(wire);
const issues: TreeSpecIssue[] = lintTreeSpecGraph(wire);
if (parsed.value) {
    const rebuilt: TreeSpecWire = compileTreeSpec(decompileTreeSpec(parsed.value));
    validateAuthoringDocument(rebuilt);
    resolveResponseChoice(rebuilt.nodes.s, []);
    resolveAutomaticPath(rebuilt, rebuilt.start_node);
}
issues.forEach(issue => issue.path?.forEach(part => String(part)));
`;
        fs.writeFileSync(path.join(consumer, 'consumer.ts'), usage);
        fs.writeFileSync(path.join(consumer, 'tsconfig.json'), JSON.stringify({
            compilerOptions: {
                module: 'NodeNext', moduleResolution: 'NodeNext', strict: true,
                noEmit: true, skipLibCheck: false,
            },
            include: ['consumer.ts'],
        }));
        npm(['exec', '--', 'tsc', '-p', 'tsconfig.json'], consumer);
        fs.writeFileSync(path.join(consumer, 'consumer.ts'),
            `import type {TreeSpecWire} from ${JSON.stringify(pkg.name)}; const invalid: TreeSpecWire = 1;`);
        const rejected = spawnSync(process.execPath, [npmCli, 'exec', '--', 'tsc', '-p', 'tsconfig.json'], {
            cwd: consumer, encoding: 'utf8',
        });
        assert.ok(rejected.status === 1 || rejected.status === 2, 'Invalid typed consumer must be rejected');
        assert.match(rejected.stdout, /not assignable to type/);
        console.log(`smoke-package: OK (${pkg.name}@${pkg.version}; ${members.length} members; runtime, positive and negative typed consumers)`);
    } finally {
        fs.rmSync(temporary, { recursive: true, force: true });
    }
}
