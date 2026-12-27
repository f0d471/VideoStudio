import test from 'node:test';
import assert from 'node:assert/strict';
import {applicable} from '../../../tools/rules.mjs';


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
