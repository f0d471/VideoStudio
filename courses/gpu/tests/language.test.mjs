import test from 'node:test';
import assert from 'node:assert/strict';
import {readFileSync} from 'node:fs';
import {inspect,parseScript} from '../../../tools/language.mjs';

const context={type:'lesson',course:'gpu',capability:['zh-narration']};
const row=(text,id='a')=>({id,text,kind:'original'});
const cases=JSON.parse(readFileSync(new URL('../examples/language-cases.json',import.meta.url),'utf8'));
test('仅阻断明确适用的原创用语，例外保留原件位置',()=>{
  const r=row('先算账');
  assert.equal(inspect(context,[r])[0].level,'阻断');
  for(const kind of ['quote','identifier','code']){
    assert.throws(()=>inspect(context,[{...r,kind}]),/原件/);
    assert.deepEqual(inspect(context,[{...r,kind,source:'样例 1'}]),[]);
  }
  assert.deepEqual(inspect({type:'lesson',capability:['zh-narration']},[r]),[]);
  assert.equal(inspect(context,[row('这并不代表数据已经写入。')])[0].level,'提示');
});
test('正反例都保留人工核对，单独定位采样时间、断言强度与遗漏条件',()=>{
  for(const c of cases){
    const before=[{...row(c.before,c.id),keep:c.keep}];
    const scan=s=>inspect(context,[row(s,c.id)],before);
    assert.deepEqual(inspect(context,before,before),[]);
    const good=scan(c.good);
    assert.ok(good.length&&good.every(f=>f.level==='复核'&&!f.reason.includes('保护片段')));
    const bad=scan(c.bad);
    assert.ok(bad.some(f=>f.level==='复核'));
    if(c.id==='register') assert.ok(bad.some(f=>f.reason.includes('数值或单位')));
    if(c.id==='branch') assert.ok(bad.some(f=>f.level==='提示'));
    if(c.id==='condition') for(const key of ['断言强度','保护片段变化 对齐'])
      assert.ok(bad.some(f=>f.reason.includes(key)));
  }
});
test('整段删改、调序和来源变化进入复核，拒绝重复标识和空稿',()=>{
  const [a,b,c]=parseScript('a|甲/b\nb|乙\nc|丙');
  const result=inspect(context,[{...b,kind:'quote',source:'原件'},a,row('新增','d')],[a,b,c]);
  for(const key of ['删除','新增','顺序','来源']) assert.ok(result.some(f=>f.reason.includes(key)));
  assert.throws(()=>inspect(context,[a,a]),/重复/);
  assert.throws(()=>inspect(context,[]),/为空/);
});
