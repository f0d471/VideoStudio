import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {audit,auditTracks} from './course.mjs';
import {check,index} from './records.mjs';

export function roadmap(d){
  const {knowledge,tracks,videos,units,library}=d;
  const rows=index(knowledge,'知识'), done=new Set(),assigned=new Set();
  const plan=audit(d);
  check(!plan.errors.length,plan.errors.join('\n'));
  index(units,'单元');
  for(const [i,u] of units.entries()){
    check(u.goals.length&&u.question&&u.evidence&&u.sequence,u.id+' 单元目标缺失');
    for(const k of u.goals){
      const x=rows.get(k);
      check(x?.unit===i+1&&!done.has(k),k+' 单元归属错误');
      for(const dep of x.requires)check(done.has(dep),k+' 提前使用 '+dep);
      for(const key of [x.reading.object,...x.supplement??[]])
        check(library[key]||d.local?.includes(key),k+' 缺少资料 '+key);
      check(x.reading.location&&x.outcome,k+' 缺少定位或成果');
      done.add(k);
    }
  }
  check(rows.size===done.size,'单元存在漏项');
  for(const t of tracks)for(const k of t.goals){
    check(!assigned.has(k)&&rows.get(k)?.track===t.id,k+' 主责学科冲突');
    assigned.add(k);
  }
  check(assigned.size===rows.size,'学科存在漏项');
  const errors=auditTracks(d,tracks).flatMap(t=>t.errors);
  check(!errors.length,errors.join('\n'));
  for(const v of videos){
    check(v.steps.some(s=>s.reading),v.id+' 缺带读');
    for(const t of v.design.targets){
      const g=rows.get(t.id);
      check(t.source.includes(g.reading.object),v.id+' 来源脱节 '+t.id);
      if(t.scope==='full'&&g.pass)check(t.pass===g.pass&&t.task===g.assessment,t.id+' 验收不一致');
    }
  }
  for(const k of units[0].goals)check(plan.rows.find(x=>x.id===k).plan.length,k+' 首单元漏排');
  return {units:units.length,goals:done.size,tracks:tracks.length,planned:plan.rows.filter(r=>r.plan.length).length};
}
export function load(dir){
  const read=f=>JSON.parse(readFileSync(resolve(dir,f+'.json'),'utf8'));
  return {...Object.fromEntries(['knowledge','videos','tracks','objects','dimensions'].map(k=>[k,read(k)])),
    ...read('curriculum/config'),units:read('curriculum/units'),library:read('references/library')};
}
if(import.meta.url===pathToFileURL(process.argv[1]).href) console.log(roadmap(load(process.argv[2])));
