import test from 'node:test';
import assert from 'node:assert/strict';
import {review,reviewPilots} from './research.mjs';
import pilots from '../courses/gpu/research/pilots.json' with {type:'json'};
import knowledge from '../courses/gpu/knowledge.json' with {type:'json'};
import objects from '../courses/gpu/objects.json' with {type:'json'};

test('预实验记录完整也不会自动采用，采用须三类结果及决定出处',()=>{
  const p=structuredClone(pilots[0]);
  const run=()=>reviewPilots([p],knowledge,objects)[0];
  const parts=['engineering','teaching','visual'];
  p.status='candidate';
  for(const k of parts) p[k]={plan:'测试计划'};
  assert.deepEqual(run().missing,parts);
  for(const k of parts) Object.assign(p[k],{evidence:'测试位置 '+k,result:'测试记录'});
  assert.equal(run().status,'candidate');
  Object.assign(p,{status:'adopted',reason:'测试理由',decision:''});
  assert.throws(run,/出处/);
  p.decision='测试决定';
  assert.equal(run().status,'adopted');
  for(const k of parts) for(const field of ['evidence','result']){
    const prior=p[k][field];
    p[k][field]='';
    assert.throws(run,/缺少证据/);
    p[k][field]=prior;
  }
});
test('角色按任务选择，拒绝失效引用，暂缓可保留未完成项',()=>{
  const p={...pilots[0],roles:{艺术表达:'用于验证观察位置'},status:'deferred',reason:'待补证'};
  const run=patch=>reviewPilots([{...p,...patch}],knowledge,objects);
  assert.equal(run({})[0].status,'deferred');
  for(const key of ['objects','goals']) assert.throws(()=>run({[key]:['missing']}),/未定义/);
  for(const key of ['scope','transfer','vertical','reason']) assert.throws(()=>run({[key]:''}),/缺少/);
  assert.throws(()=>run({roles:{其他:'未约定'}}),/角色/);
});

function sample() {
  return {
    topics:[{id:'dep', question:'示例中后一句读了哪个值？',
      comparison:'只核对给定顺序程序中的读写关系，无法据此推断硬件执行顺序。',
      notApplicable:{book:'只核对本例',course:'未评教学顺序',spec:'沿用题设语义',history:'无演进问题',frontier:'无研究趋势判断'}}],
    findings:[{id:'f',kind:'implementation',source:'示例程序 x=p+q; y=x+1',claim:'后式读取前式的结果',scope:'顺序语义'}],
    needs:[{id:'n',task:'尝试交换两条语句',ability:'识别数据依赖',test:'能举出交换后输出改变的输入'}],
    reviews:[{id:'r',topic:'dep',findings:['f'],needs:['n'],decision:'include',reason:'用读写关系解释顺序约束',goals:['g']}],
    knowledge:[{id:'g',outcome:'能说明两次计算的依赖关系',requires:[]}]
  };
}
test('纳入目标可追溯两条路线', () => {
  assert.deepEqual(review(sample()).pending, []);
});
test('没有交叉审查时三类遗漏都可见', () => {
  assert.deepEqual(review({...sample(),reviews:[],topics:[]}).pending, ['资料未审 f','能力未审 n','目标缺少纳入决定 g']);
});
test('单边条目可暂缓或补证，不能直接纳入', () => {
  const s = sample();
  s.reviews[0].needs = [];
  assert.throws(() => review(s), /两路依据/);
  s.knowledge = [];
  s.reviews = [
    {id:'x',topic:'dep',findings:['f'],needs:[],decision:'defer',reason:'待定义课程边界',next:'范围确定后复查'},
    {id:'y',topic:'dep',findings:[],needs:['n'],decision:'investigate',reason:'缺示例',next:'补写反例'}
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
  assert.equal(review({topics:[],findings:[],needs:[],reviews:[],knowledge:[]}).pending.length, 2);
  assert.throws(() => review({...sample(), knowledge:[]}), /未定义 g/);
});
test('按专题列出六类资料，缺少来源或比较时不能结清', () => {
  const s = sample();
  const t = s.topics[0];
  delete t.notApplicable.spec;
  delete t.comparison;
  assert.deepEqual(review(s).pending, ['dep 待交叉比较','dep 规范与手册 待核查']);
  s.findings.push({...s.findings[0],id:'rule',kind:'spec',source:'测试用顺序语义说明'});
  s.reviews[0].findings.push('rule');
  t.comparison = '示例中的读取符合给定顺序语义';
  const {coverage,pending} = review(s);
  assert.deepEqual(pending, []);
  assert.ok(coverage.some(line => line.includes('规范与手册 | 已对读 | rule')));
  s.topics.push({...t,id:'other'});
  assert.ok(review(s).pending.includes('other 规范与手册 待核查'));
});
test('拒绝分类错误、无理由豁免和已有引用的豁免', () => {
  const s = sample(), skip = s.topics[0].notApplicable;
  skip.book = ' ';
  assert.throws(() => review(s), /不适用理由/);
  skip.book = '只核对本例';
  skip.implementation = '不涉及工程';
  assert.throws(() => review(s), /引用冲突/);
  s.findings[0].kind = 'misc';
  assert.throws(() => review(s), /未知资料类别/);
});
