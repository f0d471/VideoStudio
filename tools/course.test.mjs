import test from 'node:test';
import assert from 'node:assert/strict';
import {audit} from './course.mjs';

function sample() {
  return {
    knowledge: [
      {id:'a', outcome:'能指出两次计算分别读取和写入的值', requires:[]},
      {id:'b', outcome:'能判断第二次计算是否需要第一次的结果', requires:['a']},
      {id:'c', outcome:'能找出可并行的计算', requires:['b']}
    ],
    objects:[{id:'code', source:'例题 x = p + q, y = x + 1'}],
    videos:[
      {id:'one', status:'reviewed', steps:[
        {second:5, teach:['a'], use:[], objects:['code'], evidence:{a:'逐项标出输入与写回值'}}
      ]},
      {id:'two', status:'reviewed', steps:[
        {second:10, teach:['b'], use:['a'], objects:['code'], evidence:{b:'遮住 x 的值，让观众判断能否计算 y'}}
      ]}
    ]
  };
}
test('跨集依赖成立，未排课也可见', () => {
  const {errors, rows} = audit(sample());
  assert.deepEqual(errors, []);
  assert.equal(rows[2].plan.length, 0);
  assert.equal(rows[0].uses.length, 1);
});
test('同集前段讲过即可，同段不能自证', () => {
  const s = sample();
  const next = s.videos.pop().steps[0];
  s.videos[0].steps.push(next);
  assert.deepEqual(audit(s).errors, []);
  next.use = [];
  s.videos[0].steps.shift();
  next.teach.push('a');
  next.evidence.a = '指出输入';
  assert.match(audit(s).errors[0], /尚未讲授 a/);
});
test('交换两集后定位缺失', () => {
  const s = sample();
  s.videos.reverse();
  assert.match(audit(s).errors[0], /two #1 尚未讲授 a/);
});
test('计划不能补成片', () => {
  const s = sample();
  s.videos[0].status = 'planned';
  assert.match(audit(s).errors[0], /仅在计划/);
  s.videos[1].status = 'planned';
  assert.deepEqual(audit(s).errors, []);
  assert.equal(audit(s).rows[0].reviewed.length, 0);
});
test('拒绝无证据的讲授和无效引用', () => {
  const s = sample();
  delete s.videos[0].steps[0].evidence;
  assert.throws(() => audit(s), /证据/);
  s.objects = [];
  assert.throws(() => audit(s), /未定义/);
});
test('未排课的循环依赖也会报错', () => {
  const s = sample();
  s.knowledge[0].requires = ['c'];
  assert.throws(() => audit(s), /循环依赖/);
});
