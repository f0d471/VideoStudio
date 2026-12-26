import test from 'node:test';
import assert from 'node:assert/strict';
import {audit} from './course.mjs';
import {catalogEntry} from './lesson.mjs';
import lesson from '../docs/lesson.example.json' with {type:'json'};
import matrix from '../docs/branch.example.json' with {type:'json'};
import knowledge from '../courses/gpu/knowledge.json' with {type:'json'};
import dimensions from '../courses/gpu/dimensions.json' with {type:'json'};
import objects from '../courses/gpu/objects.json' with {type:'json'};

const data = () => structuredClone({knowledge,dimensions,objects,videos:[lesson]});
test('暂时移除讲解只报告新增的直接缺口，不改变原片序或验收',()=>{
  const d={...data(),videos:[structuredClone(matrix)]};
  const before=structuredClone(d);
  const {errors,omissions}=audit(d);
  assert.deepEqual(errors,[]);
  assert.deepEqual(omissions[0].missing,[{goal:'pair',place:'example-matrix #4'}]);
  assert.deepEqual(d,before);
  d.videos.unshift(lesson);
  assert.deepEqual(audit(d).omissions[0].missing,[]);
});
test('计划中的旧讲解不能替代已审分支，既有缺口单独报告',()=>{
  const v=structuredClone(matrix),d={...data(),videos:[lesson,v]};
  v.status='reviewed';
  v.steps.forEach((s,i)=>Object.assign(s,{second:i*10,evidence:{[s.teach[0]]:'示例'}}));
  assert.deepEqual(audit(d).omissions[0].missing,[{goal:'pair',place:'example-matrix #4 @30s'}]);
  v.design.targets[1].scope='partial';
  v.design.targets[1].remaining='留给点积专题';
  const result=audit(d);
  assert.ok(result.errors.some(e=>e.includes('前置仅在计划中 pair')));
  assert.deepEqual(result.omissions[0].missing,[]);
});
test('作品名独立于专业名，章节只在已审成片中使用实际时间',()=>{
  const d=data(),v=d.videos[0];
  v.artTitle='另一个片名';
  v.steps[0].second=0;
  assert.equal(catalogEntry(v).title,'向量点积');
  assert.deepEqual(catalogEntry(v).chapters[0],{title:'向量下标',step:1});
  assert.equal(catalogEntry({...v,status:'reviewed'}).chapters[0].second,0);
  delete v.design.title;
  assert.throws(()=>audit(d),/title/);
  assert.deepEqual(catalogEntry(matrix).chapters,[]);
});
test('可选名称填写时拒绝空白或错误类型',()=>{
  const d=data(),v=d.videos[0];
  v.artTitle=' ';
  assert.throws(()=>audit(d),/artTitle/);
  delete v.artTitle;
  v.steps[0].chapterTitle=42;
  assert.throws(()=>audit(d),/chapterTitle/);
});
test('长分支按位置返回，短解释无需单独标记', () => {
  assert.deepEqual(audit({...data(),videos:[matrix]}).errors,[]);
  assert.deepEqual(audit(data()).errors,[]);
  for (const key of ['entryLine','returnLine','object','focus','apply','enter','resume','goal']) {
    const v=structuredClone(matrix);
    delete v.design.branches[0][key];
    assert.throws(()=>audit({...data(),videos:[v]}),/长分支/);
  }
});
test('禁止倒序返回、返回未使用、分支交叉及分支外补讲', () => {
  for (const change of [
    (b,v)=>{b.resume='tables'},
    (b,v)=>{v.steps.at(-1).use=[]},
    (b,v)=>{v.design.branches.unshift({...b,id:'earlier',enter:'tables',resume:'dot',goal:'index'})},
    b=>{b.goal='matrix'}
  ]) {
    const v=structuredClone(matrix);
    change(v.design.branches[0],v);
    assert.throws(()=>audit({...data(),videos:[v]}),/长分支/);
  }
});
test('设计书示例可排课，计划尚无成片证据', () => {
  const {rows,errors} = audit(data());
  assert.deepEqual(errors,[]);
  const pair = rows.find(r => r.id === 'pair');
  assert.equal(pair.plan.length,1);
  assert.equal(pair.reviewed.length,0);
});
test('制作前必须填写主题、主要目标、逐项目标和验收依据', () => {
  for (const key of ['title','main','topic','question','mechanism','boundary','targets']) {
    const d=data();
    delete d.videos[0].design[key];
    assert.throws(()=>audit(d),/教学设计书/);
  }
  for (const key of ['task','pass','source','depth','outcome','scope']) {
    const d=data();
    delete d.videos[0].design.targets[1][key];
    assert.throws(()=>audit(d),/教学设计书/);
  }
  const d=data();
  d.videos[0].design.targets.shift();
  assert.throws(()=>audit(d),/漏列/);
  delete d.videos[0].design;
  assert.throws(()=>audit(d),/教学设计书/);
});
test('局部讲解保留证据，不能抵扣全课目标或满足完整前置', () => {
  const d=data(), v=d.videos[0], t=v.design.targets[0];
  d.knowledge.find(g=>g.id==='index').dimensions.depth=['工程实现'];
  assert.throws(()=>audit(d),/深度与全课/);
  t.scope='partial';
  assert.throws(()=>audit(d),/后续责任/);
  t.remaining='在数组实现专题中实现按下标取值';
  v.status='reviewed';
  v.steps.forEach((s,i)=>Object.assign(s,{second:i,evidence:{[s.teach[0]]:'逐项追踪'}}));
  const {rows,errors}=audit(d);
  assert.match(errors[0],/尚未讲授 index/);
  const g=rows.find(g=>g.id==='index');
  assert.equal(g.lessons[0].evidence,'逐项追踪');
  assert.equal(g.plan.length+g.reviewed.length,0);
});
