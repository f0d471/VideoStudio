import test from 'node:test';
import assert from 'node:assert/strict';
import {review} from './research.mjs';

function sample() {
  return {
    findings:[{id:'f',source:'示例程序 x=p+q; y=x+1',claim:'后式读取前式的结果',scope:'顺序语义'}],
    needs:[{id:'n',task:'尝试交换两条语句',ability:'识别数据依赖',test:'能举出交换后输出改变的输入'}],
    reviews:[{id:'r',findings:['f'],needs:['n'],decision:'include',reason:'用读写关系解释顺序约束',goals:['g']}],
    knowledge:[{id:'g',outcome:'能说明两次计算的依赖关系',requires:[]}]
  };
}
test('纳入目标可追溯两条路线', () => {
  assert.deepEqual(review(sample()).pending, []);
});
test('没有交叉审查时三类遗漏都可见', () => {
  assert.deepEqual(review({...sample(),reviews:[]}).pending, ['资料未审 f','能力未审 n','目标缺少纳入决定 g']);
});
test('单边条目可暂缓或补证，不能直接纳入', () => {
  const s = sample();
  s.reviews[0].needs = [];
  assert.throws(() => review(s), /两路依据/);
  s.knowledge = [];
  s.reviews = [
    {id:'x',findings:['f'],needs:[],decision:'defer',reason:'待定义课程边界',next:'范围确定后复查'},
    {id:'y',findings:[],needs:['n'],decision:'investigate',reason:'缺示例',next:'补写反例'}
  ];
  const {decisions,pending} = review(s);
  assert.match(decisions[0], /仅资料/);
  assert.match(decisions[1], /仅能力/);
  assert.deepEqual(pending,['y 补写反例']);
});
test('冲突记录必须说明怎样验证', () => {
  const s = sample();
  const r = s.reviews[0];
  delete r.goals;
  r.decision = 'conflict';
  assert.throws(() => review(s), /next/);
  r.next = '核对变量初值';
  assert.ok(review(s).pending.includes('r 核对变量初值'));
});
test('空路线、失效引用不能通过', () => {
  assert.equal(review({findings:[],needs:[],reviews:[],knowledge:[]}).pending.length, 2);
  assert.throws(() => review({...sample(), knowledge:[]}), /未定义 g/);
});
