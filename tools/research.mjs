import {existsSync,readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {check, text, index, refs} from './records.mjs';

const kinds = new Map(Object.entries({
  book:'教材与专著', course:'大学课程', spec:'规范与手册',
  history:'经典论文与技术史', implementation:'工程实现与实验', frontier:'前沿研究'
}));

// Pilot records track a proposed use, independently of source inventory and course coverage.
export function reviewPilots(pilots, knowledge, objects) {
  index(pilots,'对象预实验');
  const goals=index(knowledge,'知识'), sources=index(objects,'对象');
  return pilots.map(p=>{
    check(['candidate','adopted','deferred','rejected'].includes(p.status),p.id+' 状态无效');
    for(const key of ['name','question','scope','vertical','transfer'])
      check(text(p[key]),p.id+' 缺少 '+key);
    check(refs(p.goals,goals,p.id).length,p.id+' 缺少目标');
    refs(p.objects,sources,p.id);
    const roles=Object.entries(p.roles??{});
    check(roles.length&&roles.every(([k,v])=>['核心研究','应用','基础教学','艺术表达'].includes(k)&&text(v)),p.id+' 角色无效');
    const missing=[];
    for(const key of ['engineering','teaching','visual']){
      const stage=p[key];
      check(text(stage?.plan),p.id+' 缺少预实验设计 '+key);
      if(!text(stage.evidence)||!text(stage.result)) missing.push(key);
    }
    if(p.status!=='candidate') check(text(p.reason),p.id+' 缺少决定理由');
    if(p.status==='adopted'){
      check(!missing.length,p.id+' 采用前缺少证据或结果 '+missing.join('、'));
      check(text(p.decision),p.id+' 缺少采用决定出处');
    }
    return {id:p.id,name:p.name,status:p.status,missing};
  });
}

export function review({findings, needs, reviews, knowledge, topics}) {
  const areas = index(topics, '研究专题');
  const evidence = new Map(topics.map(t => [t.id, new Set()]));
  const sources = index(findings, '资料');
  const skills = index(needs, '能力');
  const goals = index(knowledge, '目标');
  index(reviews, '审查');
  const pending = [], decisions = [];
  const seen = new Set(), used = new Set(), linked = new Set();
  function requireFields(row, fields) {
    for (const key of fields) check(text(row[key]), row.id + ' 缺少 ' + key);
  }
  for (const f of findings) {
    requireFields(f, ['source','claim','scope','kind']);
    check(kinds.has(f.kind), f.id + ' 未知资料类别 ' + f.kind);
  }
  for (const n of needs) requireFields(n, ['task','ability','test']);
  if (!sources.size) pending.push('资料路线为空');
  if (!skills.size) pending.push('能力路线为空');
  for (const r of reviews) {
    requireFields(r, ['decision','reason','topic']);
    check(areas.has(r.topic), r.id + ' 未定义专题 ' + r.topic);
    const a = refs(r.findings, sources, r.id);
    const b = refs(r.needs, skills, r.id);
    check(a.length || b.length, r.id + ' 未引用任何记录');
    const side = !a.length ? '仅能力' : !b.length ? '仅资料' : '双方';
    if (r.decision === 'include') {
      check(a.length && b.length, r.id + ' 纳入需要两路依据');
      check(refs(r.goals, goals, r.id).length, r.id + ' 缺少学习目标');
      for (const id of r.goals) linked.add(id);
    } else {
      check(r.goals === undefined || (Array.isArray(r.goals) && !r.goals.length), r.id + ' 尚未纳入');
      check(['exclude','defer','conflict','investigate'].includes(r.decision), r.id + ' 决策无效');
      if (r.decision !== 'exclude') requireFields(r, ['next']);
      if (['conflict','investigate'].includes(r.decision)) pending.push(r.id + ' ' + r.next);
    }
    for (const id of a) {
      seen.add(id);
      evidence.get(r.topic).add(id);
    }
    for (const id of b) used.add(id);
    decisions.push([r.id, r.topic, side, a.join(','), b.join(','), r.decision, r.goals?.join(','), r.reason, r.next].filter(Boolean).join(' | '));
  }
  const coverage = [];
  for (const t of topics) {
    requireFields(t, ['question']);
    const skip = t.notApplicable ?? {};
    refs(Object.keys(skip), kinds, t.id);
    const ids = [...evidence.get(t.id)];
    if (!ids.length) pending.push(t.id + ' 缺少专题资料');
    if (!text(t.comparison)) pending.push(t.id + ' 待交叉比较');
    coverage.push(t.id + ' | ' + t.question);
    for (const [kind, label] of kinds) {
      const matches = ids.filter(id => sources.get(id).kind === kind);
      const at = t.id + ' ' + label;
      if (Object.hasOwn(skip, kind)) {
        check(text(skip[kind]) && !matches.length, at + ' 不适用理由为空或与引用冲突');
        coverage.push(at + ' | 不适用 | ' + skip[kind]);
      } else if (matches.length) coverage.push(at + ' | 已对读 | ' + matches.join(','));
      else pending.push(at + ' 待核查');
    }
    if (text(t.comparison)) coverage.push(t.id + ' | 比较 | ' + t.comparison);
  }
  for (const id of sources.keys()) if (!seen.has(id)) pending.push('资料未审 ' + id);
  for (const id of skills.keys()) if (!used.has(id)) pending.push('能力未审 ' + id);
  for (const id of goals.keys()) if (!linked.has(id)) pending.push('目标缺少纳入决定 ' + id);
  return {pending, decisions, coverage};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  const dir = args.find(a => !a.startsWith('--'));
  if (!dir || dir.startsWith('-')) throw new Error('请指定课程目录 courses/<id>');
  const load = file => JSON.parse(readFileSync(resolve(dir, file + '.json'), 'utf8'));
  if(existsSync(resolve(dir,'research/pilots.json'))){
    const pilots=reviewPilots(load('research/pilots'),load('knowledge'),load('objects'));
    for(const p of pilots) console.log('对象预实验',p.id,p.name,p.status,'| 未登记完整结果',p.missing.join('、')||'无');
  }
  const {pending, decisions, coverage} = review({
    topics:load('research/topics'),
    findings:load('research/findings'), needs:load('research/needs'),
    reviews:load('research/reviews'), knowledge:load('knowledge')
  });
  for (const line of coverage) console.log(line);
  for (const line of decisions) console.log(line);
  for (const line of pending) console.log('待处理 | ' + line);
  console.log('审查记录 %d，待处理 %d', decisions.length, pending.length);
  if (args.includes('--complete') && pending.length) process.exitCode = 1;
}
