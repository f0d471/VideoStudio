import test from 'node:test';
import assert from 'node:assert/strict';
import {reportTrials} from './trials.mjs';

const goals = [{id:'pair'}];
const sample = {id:'a',participant:'p',version:'v1',goal:'pair',kind:'理解',
  support:'提示',task:'写出部分和',criterion:'各轮均正确',observation:'提示后写对',result:'达到'};

test('未试学保持未知，提示和独立复测分开列出',()=>{
  assert.match(reportTrials(goals,[])[0],/未知/);
  const retry = {...sample,id:'b',support:'独立',result:'未达到',observation:'漏加第二项'};
  const lines = reportTrials(goals,[sample,retry]);
  assert.match(lines[0],/提示 \| 达到/);
  assert.match(lines[1],/独立 \| 未达到/);
  assert.throws(()=>reportTrials(goals,[sample,sample]),/重复/);
});
test('迁移需明确变化，工程需记录实践证据，拒绝未知目标和缺失条件',()=>{
  const run = patch => reportTrials(goals,[{...sample,...patch}]);
  assert.throws(()=>run({kind:'迁移'}),/change/);
  assert.throws(()=>run({kind:'工程'}),/artifact/);
  assert.throws(()=>run({goal:'missing'}),/未知目标/);
  assert.throws(()=>run({support:''}),/帮助程度/);
  assert.throws(()=>run({observation:' '}),/observation/);
  assert.equal(run({kind:'工程',artifact:'fixture/run.log'}).length,1);
});
