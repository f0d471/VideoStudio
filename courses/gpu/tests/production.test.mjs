import test from 'node:test';
import assert from 'node:assert/strict';
import {plan, sampleBoundary} from '../../../tools/production.mjs';
import tasks from '../research/art-01-plan.json' with {type:'json'};

test('仅改标注跳过三维任务，改相机同步更新投影与画面', () => {
  const ids = changes => plan(tasks, changes).map(t => t.id);
  assert.deepEqual(ids(['labels']), ['labels','preview','review']);
  assert.deepEqual(ids(['camera','labels']), ['camera','surface','projection','labels','preview','review']);
  assert.deepEqual(ids(['sound']), ['sound','preview','review']);
});

test('任务按依赖排序，拒绝失效引用与循环', () => {
  const a = {id:'a',tool:'A',requires:['b']}, b = {id:'b',tool:'B',requires:[]};
  assert.deepEqual(plan([a,b]), [b,a]);
  assert.throws(() => plan([a]), /未定义/);
  assert.throws(() => plan([a,b],['x']), /未定义/);
  b.requires.push('a');
  assert.throws(() => plan([a,b]), /循环/);
});

test('分数帧率逐段取采样边界，避免逐帧取整漂移', () => {
  const at = f => sampleBoundary(f,30000,1001,48000);
  assert.equal(at(1),1601n);
  assert.equal(at(2)-at(1),1602n);
  assert.equal(at(30000),48048000n);
  assert.throws(() => at(-1), /无效/);
});
