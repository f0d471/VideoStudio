import test from 'node:test';
import assert from 'node:assert/strict';
import {applicable,selectRules} from './rules.mjs';

const math = {type:'lesson',subject:['math'],capability:['derivation','zh-narration']};
const ids = context => applicable(context).map(r=>r.id);

test('作品类型、课程、学科与表达能力独立组合',()=>{
  const gpu = {...math,course:'gpu',subject:['architecture','math']};
  assert.ok(ids(gpu).includes('GPU-001'));
  assert.ok(ids(gpu).includes('GPU-ZH-001'));
  assert.ok(!ids({...math,course:'gpu'}).includes('GPU-001'));
  assert.ok(!ids({...gpu,type:'art-study'}).includes('GPU-001'));
  assert.ok(!ids(math).some(id=>id.startsWith('GPU-')));
  for(const c of [math,gpu]) assert.ok(ids(c).includes('MATH-001'));
});
test('美术偏好与研究假设保留强度，发行配置按需选用',()=>{
  const art={type:'art-study',capability:['miniature']};
  assert.equal(applicable(art).find(r=>r.id==='ART-001').level,'艺术偏好');
  assert.equal(applicable({...math,capability:['voxel']}).find(r=>r.id==='VOXEL-001').level,'研究假设');
  assert.ok(!ids(art).includes('LESSON-001'));
  assert.ok(!ids(art).includes('SDR-001'));
  assert.ok(ids({...art,profile:'sdr-001'}).includes('SDR-001'));
});
test('局部规则要求同一作品和全部条件，拒绝范围与依据缺失',()=>{
  const when={work:'one',scene:'wide',capability:['a','b']};
  const rule={...applicable(math)[0],when};
  const c={type:'lesson',...when};
  assert.equal(selectRules([rule],c).length,1);
  for(const patch of [{work:'two'},{capability:['a']}])
    assert.equal(selectRules([rule],{...c,...patch}).length,0);
  assert.throws(()=>selectRules([rule],{type:'lesson',scene:'wide'}),/作品/);
  assert.throws(()=>selectRules([{...rule,source:''}],c),/source/);
  assert.throws(()=>selectRules([rule,rule],c),/重复/);
  assert.throws(()=>applicable({...math,course:'../gpu'}),/无效范围/);
});
