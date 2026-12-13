import {readFileSync} from "node:fs";
import {describe, it, expect} from "vitest";
import {parseTreeSpecWire, compileTreeSpec, decompileTreeSpec, validateAuthoringDocument} from "../src/index";
import {decodeResponse, decodeResponseMatch, resolveResponseChoice, responseIssues} from "../src/response";
import type {TreeSpecWire, TreeSpecNodeWire} from "../src/types";
const raw: unknown = JSON.parse(readFileSync(new URL("./fixtures/multiple-response-valid.json", import.meta.url), "utf8"));
function fixture(): TreeSpecWire { const result = parseTreeSpecWire(raw); if (!result.value) throw new Error(JSON.stringify(result.issues)); return structuredClone(result.value); }

describe("multiple response routing", () => {
 it("preserves the contract through strict authoring and compile/decompile", () => {
  const wire = fixture(); expect(validateAuthoringDocument(wire).issues).toEqual([]);
  expect(compileTreeSpec(decompileTreeSpec(wire))).toMatchObject(wire);
 });
 it.each([[['1','4'],'risk'], [['4','1'],'risk'], [['2','5'],'success'], [['3'],'compromised'], [['2','3','5'],'otherwise'], [[],'otherwise'], [['1','2','3','4','5'],'otherwise']] as const)("routes %j to %s", (answers, route) => expect(resolveResponseChoice(fixture().nodes.question, answers)).toBe(route));
 it("rejects duplicate or unknown submitted IDs", () => { const node=fixture().nodes.question; expect(resolveResponseChoice(node,['2','2','5'])).toBeNull(); expect(resolveResponseChoice(node,['unknown'])).toBeNull(); });
 it("supports an explicit empty set before fallback", () => { const node=fixture().nodes.question; node.choices?.push({id:'empty',label:'Empty',match:{selected:[]}}); expect(resolveResponseChoice(node,[])).toBe('empty'); });
 it("requires version 2 so old players reject new semantics", () => {const wire=fixture(); delete wire.wire_version; expect(parseTreeSpecWire(wire).issues).toContainEqual(expect.objectContaining({code:'unsupported_wire_version'})); });
 it("reports invalid rules at stable paths", () => {
  const node=fixture().nodes.question; node.choices=[{id:'a',label:'A',match:{selected:['missing','missing']}},{id:'b',label:'B',match:{selected:['missing','missing']}},{id:'c',label:'C'}];
  expect(responseIssues(node,'question').map(issue=>issue.path)).toEqual([
   ['tree_spec','nodes','question','choices',0,'match','selected'],['tree_spec','nodes','question','choices',1,'match','selected'],['tree_spec','nodes','question','choices',1,'match'],['tree_spec','nodes','question','choices',2,'match'],['tree_spec','nodes','question','choices']]);
  expect(resolveResponseChoice(node,['1'])).toBeNull();
 });
 it("rejects empty or duplicate options, multiple fallbacks, and matching on single responses", () => {
  const node=fixture().nodes.question; node.response={type:'multiple',options:[]};expect(responseIssues(node,'q').length).toBeGreaterThan(0);
  node.response={type:'multiple',options:[{id:'1',label:'1'},{id:'1',label:'2'}]}; expect(responseIssues(node,'q')[0].path).toEqual(['tree_spec','nodes','q','response','options']);
  node.choices=[{id:'a',label:'A',match:{otherwise:true}},{id:'b',label:'B',match:{otherwise:true}}]; expect(responseIssues(node,'q').at(-1)?.path).toEqual(['tree_spec','nodes','q','choices']);
  node.response={type:'single'};expect(responseIssues(node,'q')[0].path).toEqual(['tree_spec','nodes','q','response']);
  const single: TreeSpecNodeWire={type:'prompt',prompt:'Choose',choices:[{id:'a',label:'A'}]};expect(responseIssues(single,'s')).toEqual([]);expect(resolveResponseChoice(single,['a'])).toBeNull();
 });
 it.each([null,1,{}, {type:'unknown'},{type:'single',extra:1},{type:'multiple',options:null},{type:'multiple',options:[],extra:1},{type:'multiple',options:[null]},{type:'multiple',options:[{id:'',label:'A'}]},{type:'multiple',options:[{id:'a',label:''}]},{type:'multiple',options:[{id:'a',label:'A',extra:1}]}])("rejects malformed response %j", value=>expect(decodeResponse(value)).toBeNull());
 it("decodes explicit single responses",()=>expect(decodeResponse({type:'single'})).toEqual({type:'single'}));
 it.each([null,1,{}, {otherwise:false},{selected:['a'],otherwise:true},{selected:'a'},{selected:[1]},{selected:['']}])("rejects malformed matching %j", value=>expect(decodeResponseMatch(value)).toBeNull());
 it("reports malformed known fields without throwing",()=>{const wire=fixture(); const invalid: unknown={...wire,nodes:{question:{...wire.nodes.question,response:{type:'bad'},choices:[{id:'bad',label:'Bad',match:{selected:1}}]}}};expect(parseTreeSpecWire(invalid).issues).toContainEqual(expect.objectContaining({code:'invalid_field_value',path:['tree_spec','nodes','question','response']}));});
 it("preserves single-response fields without inventing rules",()=>{const wire: TreeSpecWire={start_node:'s',nodes:{s:{type:'prompt',prompt:'Choose',response:{type:'single'},choices:[{id:'a',label:'A'}]}},transitions:[{from:['s','a'],to:'END',outcome:'safe'}]};expect(parseTreeSpecWire(wire).value).toEqual(wire);expect(compileTreeSpec(decompileTreeSpec(wire))).toMatchObject(wire);});
});

it("reports missing route collections for multiple responses",()=>{const node: TreeSpecNodeWire={response:{type:'multiple',options:[{id:'a',label:'A'}]}};expect(responseIssues(node,'q').length).toBeGreaterThan(0);expect(resolveResponseChoice(node,[])).toBeNull();});

const parityCases: {name:string;value:TreeSpecWire;paths:(string|number)[][]}[] = JSON.parse(readFileSync(new URL('./fixtures/multiple-response-cases.json',import.meta.url),'utf8'));
it.each(parityCases)("matches Python semantic diagnostics: $name",({value,paths})=>{const issues=parseTreeSpecWire(value).issues.filter(issue=>issue.code==='invalid_response_rule');expect(issues.map(issue=>issue.path)).toEqual(paths);});

it('rejects reversed duplicate exact sets without changing raw Unicode identities', () => {
 const node: TreeSpecNodeWire={response:{type:'multiple',options:[{id:'é',label:'Composed'},{id:'e\u0301',label:'Decomposed'}]},choices:[{id:'one',label:'One',match:{selected:['é','e\u0301']}},{id:'two',label:'Two',match:{selected:['e\u0301','é']}},{id:'fallback',label:'Otherwise',match:{otherwise:true}}]};
 expect(responseIssues(node,'question').map(issue=>issue.path)).toEqual([['tree_spec','nodes','question','choices',1,'match']]);
 expect(resolveResponseChoice(node,['é','e\u0301'])).toBeNull();
 expect(node.choices?.[0].match).toEqual({selected:['é','e\u0301']});
});
