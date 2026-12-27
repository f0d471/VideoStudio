import test from 'node:test';
import assert from 'node:assert/strict';
import {roadmap,load} from '../../../tools/roadmap.mjs';
import {fileURLToPath} from 'node:url';
const read=()=>load(fileURLToPath(new URL('../',import.meta.url)));
test('正式计划按单元、主责学科和独立顺序核查',()=>assert.ok(roadmap(read()).planned>0));
test('拦截未教先用、失效原件和漏排',()=>{
  const a=read();a.units[0].goals.reverse();assert.throws(()=>roadmap(a),/提前/);
  const b=read();delete b.library['intro.html'];assert.throws(()=>roadmap(b),/资料/);
  const c=read();c.tracks[0].goals.pop();assert.throws(()=>roadmap(c),/漏项/);
});
