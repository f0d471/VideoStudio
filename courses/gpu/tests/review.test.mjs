import test from 'node:test';
import assert from 'node:assert/strict';
import {review} from '../../../tools/review.mjs';
import example from '../examples/review.example.json' with {type:'json'};

function fixture() {
  const data=structuredClone(example);
  data.mode='release';
  data.checks.forEach((c,i)=>c.result={status:'pass',revision:data.tasks[i].revision,
    inputs:Object.fromEntries(data.tasks.slice(0,i).map(t=>[t.id,t.revision])),
    evidence:'fixture',reviewer:'independent fixture',crosscheck:'fixture RTL'});
  return data;
}
test('只重查变更及下游，版本过期不得沿用通过记录',()=>{
  const d=fixture();
  assert.ok(review(d).ready);
  assert.deepEqual(review(d,['view']).rows.map(r=>r.status),['通过','需复验','需复验']);
  d.tasks[0].revision='new';
  assert.deepEqual(review(d).rows.map(r=>r.status),['需复验','等待上游','等待上游']);
  d.checks[0].result.revision='new';
  assert.deepEqual(review(d).rows.map(r=>r.status),['通过','需复验','等待上游']);
});
test('未验、失败、缺少独立依据和遗漏强制要求不能通过',()=>{
  const d=fixture();
  assert.equal(review(example).conclusion,'仅供实验复查');
  assert.ok(!review(example).ready);
  delete d.checks[2].result.crosscheck;
  assert.equal(review(d).rows[2].status,'待独立核验');
  d.checks[0].result.status='fail';
  assert.equal(review(d).rows[0].status,'失败');
  const missing=fixture();
  missing.context.profile='sdr-001';
  assert.deepEqual(review(missing).missing,['SDR-001']);
  assert.ok(!review(missing).ready);
});
test('拒绝缺失证据、失效任务和把研究假设当成交付门禁',()=>{
  const d=fixture();
  d.context={type:'lesson',capability:['voxel']};
  assert.ok(review(d).missing.includes('CAPTION-001'));
  d.checks[0].rule='VOXEL-001';
  assert.throws(()=>review(d),/强制规则/);
  delete d.checks[0].rule;
  delete d.checks[0].result.evidence;
  assert.throws(()=>review(d),/证据/);
  d.checks[0].task='absent';
  assert.throws(()=>review(d),/未知任务/);
});
