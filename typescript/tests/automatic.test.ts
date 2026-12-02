import {readFileSync} from 'node:fs';
import {expect,it} from 'vitest';
import {automaticNodeIssues,resolveAutomaticPath,parseTreeSpecWire,validateAuthoringDocument,compileTreeSpec,decompileTreeSpec,type TreeSpecWire} from '../src/index';
function fixture():TreeSpecWire {return JSON.parse(readFileSync(new URL('./fixtures/automatic-node-valid.json',import.meta.url),'utf8'));}
it('parses, validates and roundtrips mirrored automatic nodes without choices',()=>{
 const value=fixture();expect(parseTreeSpecWire(value).value).not.toBeNull();expect(validateAuthoringDocument(value).value).not.toBeNull();expect(compileTreeSpec(decompileTreeSpec(value)).nodes.intro.next).toBe('question');expect(compileTreeSpec(decompileTreeSpec(value)).wire_version).toBe(3);expect(resolveAutomaticPath(value,'intro')).toBe('question');expect(automaticNodeIssues(value)).toEqual([]);
});
it('rejects malformed next values and reports unsafe automatic configurations',()=>{
 const value=fixture();expect(parseTreeSpecWire({...value,nodes:{...value.nodes,intro:{...value.nodes.intro,next:9}}}).value).toBeNull();
 value.wire_version=2;value.nodes.intro.choices=[{id:'x',label:'X'}];value.nodes.intro.response={type:'multiple',options:[]};value.nodes.intro.next='missing';
 expect(automaticNodeIssues(value).map(issue=>issue.path?.at(-1))).toEqual(['intro','choices','response','next']);
 delete value.nodes.intro.choices;value.nodes.intro.options=[{id:'x',label:'X'}];expect(automaticNodeIssues(value)).toHaveLength(4);
 delete value.nodes.intro.options;delete value.nodes.intro.next;expect(automaticNodeIssues(value)).toHaveLength(3);
});
it('fails closed on missing targets and automatic cycles but resolves chains',()=>{
 const value=fixture();expect(resolveAutomaticPath(value,'absent')).toBeNull();delete value.nodes.intro.next;expect(resolveAutomaticPath(value,'intro')).toBeNull();value.nodes.intro.next='intro';expect(resolveAutomaticPath(value,'intro')).toBeNull();expect(parseTreeSpecWire(value).issues.some(issue=>issue.code==='no_terminal_path')).toBe(true);value.nodes.second={type:'node',prompt:'More',choices:[],next:'question'};value.nodes.intro.next='second';expect(resolveAutomaticPath(value,'intro')).toBe('question');
});
it('allows multiple responses alongside automatic display nodes under v3',()=>{
 const value=fixture();value.nodes.question.response={type:'multiple',options:[{id:'a',label:'A'}]};value.nodes.question.choices=[{id:'yes',label:'Continue',match:{otherwise:true}}];expect(parseTreeSpecWire(value).value).not.toBeNull();
});
