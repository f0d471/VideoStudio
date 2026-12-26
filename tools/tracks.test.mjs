import test from 'node:test';
import assert from 'node:assert/strict';
import {audit,auditTracks} from './course.mjs';
import dot from '../docs/lesson.example.json' with {type:'json'};
import matrix from '../docs/branch.example.json' with {type:'json'};
import knowledge from '../courses/gpu/knowledge.json' with {type:'json'};
import dimensions from '../courses/gpu/dimensions.json' with {type:'json'};
import objects from '../courses/gpu/objects.json' with {type:'json'};
import tracks from '../courses/gpu/tracks.json' with {type:'json'};

const onlyMatrix=structuredClone(matrix);
onlyMatrix.steps=onlyMatrix.steps.slice(-1);
onlyMatrix.design.targets=onlyMatrix.design.targets.slice(-1);
delete onlyMatrix.design.branches;
const data={knowledge,objects,dimensions,videos:[dot,onlyMatrix]};

test('独立路径按自己的首集检查带读，原件必须在当前段落出现',()=>{
  const d=structuredClone(data);
  const step=d.videos[1].steps[0];
  for(const key of ['object','excerpt','guide','inference']){
    const copy=structuredClone(d);
    delete copy.videos[1].steps[0].reading[key];
    assert.throws(()=>audit(copy),/带读缺少/);
  }
  step.objects=[];
  assert.throws(()=>audit(d),/带读原件/);
  delete step.reading;
  assert.deepEqual(audit(d).errors,[]);
  assert.match(auditTracks(d,[{...track,videos:[onlyMatrix.id]}])[0].errors[0],/首集缺少/);
  delete d.videos[0].steps[1].reading;
  assert.match(audit(d).errors[0],/首集缺少/);
});
const track={id:'math',name:'数学',scope:'矩阵运算',motivation:'怎样确定输出形状？',
  goals:['matrix'],videos:[dot.id,onlyMatrix.id]};

test('默认顺序通过，独立观看仍须从头检查，跨路径共享同一集',()=>{
  assert.deepEqual(audit(data).errors,[]);
  const [a,b,c]=auditTracks(data,[track,{...track,id:'short',videos:[onlyMatrix.id]},
    {...track,id:'reverse',videos:[...track.videos].reverse()}]);
  assert.deepEqual(a.errors,[]);
  assert.deepEqual(a.support,['index','pair']);
  assert.deepEqual(a.pending,['index','pair','matrix']);
  assert.deepEqual(b.unplanned,['index','pair']);
  assert.match(b.errors[0],/short .*尚未讲授 pair/);
  assert.match(c.errors[0],/reverse .*尚未讲授 pair/);
});
test('不同学科共用已审讲解，未排课仍有缺口，失效引用报错',()=>{
  const v=structuredClone(matrix);
  v.status='reviewed';
  v.steps.forEach((s,i)=>Object.assign(s,{second:i,evidence:Object.fromEntries(s.teach.map(id=>[id,'逐项演算']))}));
  const result=auditTracks({...data,videos:[v]},[track,{...track,id:'other'}].map(t=>({...t,videos:[v.id]})));
  for(const r of result) assert.deepEqual([...r.errors,...r.pending,...r.unplanned,...r.unreviewed],[]);
  for(const r of auditTracks({...data,videos:[]},tracks.map(t=>({...t,videos:[]})))) assert.ok(r.unplanned.length);
  for(const key of ['goals','videos']) assert.throws(()=>auditTracks(data,[{...track,[key]:['unknown']}]),/未定义/);
});
