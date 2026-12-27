import test from 'node:test';
import assert from 'node:assert/strict';
import {audit as courseAudit} from '../../../tools/course.mjs';
// Isolate dependency tests from the separate lesson design tests.
const audit = data => courseAudit(data, {requireDesign:false});
import {progression} from '../../../tools/progression.mjs';
import {selectGoals} from '../../../tools/dimensions.mjs';
import dimensions from '../dimensions.json' with {type:'json'};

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
test('同一对象分阶段复查，首轮讲授不抵扣后续计划和研究缺口', () => {
  const data = sample();
  data.videos[1].status = 'planned';
  const paths = [{id:'p',name:'依赖',stages:[
    {id:'start',question:'读写什么？',goals:['a']},
    {id:'later',question:'需要等待吗？',goals:['b','c'],gap:'验证硬件实现'}
  ]}];
  const {stages,pending} = progression(paths,audit(data).rows);
  assert.deepEqual(stages.flatMap(s => s.items.map(i => i.status)),['已审讲解','已排待审','未排课']);
  assert.match(stages[0].items[0].locations[0],/@5s/);
  assert.deepEqual(pending,['p/later 待研究 验证硬件实现']);
});

test('路径检查遗漏、重复、空阶段和无效引用，允许跨路径共享', () => {
  const {rows} = audit(sample());
  const path = goals => ({id:'p',name:'依赖',stages:[{id:'s',question:'如何并行？',goals}]});
  assert.deepEqual(progression([path(['a','b'])],rows).pending,['c 未归入学习路径']);
  assert.deepEqual(progression([path(['a','b']),{...path(['b','c']),id:'q'}],rows).pending,[]);
  for (const ids of [[],['a','a'],['x']]) assert.throws(() => progression([path(ids)],rows));
});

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

function tagged() {
  const s = sample();
  s.dimensions = dimensions;
  for (const g of s.knowledge) g.dimensions = {
    field:['算法'], layer:['算法'], problem:['哪些计算可以同时进行'], depth:['理论与应用']
  };
  s.knowledge[1].dimensions.field.push('编译器');
  s.knowledge[1].objects = ['code'];
  return s;
}

test('多维交集保留前置引用，跨学科目标只计一次', () => {
  const s = tagged();
  const {rows, errors} = audit(s);
  assert.deepEqual(errors, []);
  assert.equal(rows.length, 3);
  const subset = selectGoals(rows, dimensions, s.objects, ['field=算法','field=编译器','object=code']);
  assert.deepEqual(subset.map(r => r.id), ['b']);
  assert.deepEqual(subset[0].requires, ['a']);
  assert.equal(subset[0].reviewed.length, 1);
  assert.throws(() => selectGoals(rows, dimensions, s.objects, ['fields=算法']), /无效/);
});

test('未排课目标也检查分类、深度和工程对象', () => {
  const s = tagged(), g = s.knowledge[2];
  g.dimensions.depth.push('工程实现');
  assert.throws(() => audit(s), /只能选一项/);
  g.dimensions.depth = [];
  assert.throws(() => audit(s), /缺少分类/);
  g.dimensions.depth = ['未知'];
  assert.throws(() => audit(s), /未定义/);
  g.dimensions.depth = ['工程实现'];
  g.objects = ['missing'];
  assert.throws(() => audit(s), /未定义 missing/);
});
