import { runSmokePackage } from './smoke-package-lib.mjs';

runSmokePackage({
    runtimeChecks: [
        {
            subpath: '.',
            exports: ['TREESPEC_WIRE_VERSION', 'lintTreeSpecWire', 'lintTreeSpecGraph', 'parseTreeSpecWire', 'compileTreeSpec', 'validateAuthoringDocument', 'MAX_AUTHORING_JSON_NUMBER'],
        },
    ],
    typecheckSubpaths: ['.'],
});
