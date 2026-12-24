import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {check, text, index, refs} from './records.mjs';

export function review({findings, needs, reviews, knowledge}) {
  const sources = index(findings, '资料');
  const skills = index(needs, '能力');
  const goals = index(knowledge, '目标');
  index(reviews, '审查');
  const pending = [], decisions = [];
  const seen = new Set(), used = new Set(), linked = new Set();
  function requireFields(row, fields) {
    for (const key of fields) check(text(row[key]), row.id + ' 缺少 ' + key);
  }
  for (const f of findings) requireFields(f, ['source','claim','scope']);
  for (const n of needs) requireFields(n, ['task','ability','test']);
  if (!sources.size) pending.push('资料路线为空');
  if (!skills.size) pending.push('能力路线为空');
  for (const r of reviews) {
    requireFields(r, ['decision','reason']);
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
    for (const id of a) seen.add(id);
    for (const id of b) used.add(id);
    decisions.push([r.id, side, a.join(','), b.join(','), r.decision, r.goals?.join(','), r.reason, r.next].filter(Boolean).join(' | '));
  }
  for (const id of sources.keys()) if (!seen.has(id)) pending.push('资料未审 ' + id);
  for (const id of skills.keys()) if (!used.has(id)) pending.push('能力未审 ' + id);
  for (const id of goals.keys()) if (!linked.has(id)) pending.push('目标缺少纳入决定 ' + id);
  return {pending, decisions};
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const args = process.argv.slice(2);
  const dir = args.find(a => !a.startsWith('--')) ?? 'courses/gpu';
  const load = file => JSON.parse(readFileSync(resolve(dir, file + '.json'), 'utf8'));
  const {pending, decisions} = review({
    findings:load('research/findings'), needs:load('research/needs'),
    reviews:load('research/reviews'), knowledge:load('knowledge')
  });
  for (const line of decisions) console.log(line);
  for (const line of pending) console.log('待处理 | ' + line);
  console.log('审查记录 %d，待处理 %d', decisions.length, pending.length);
  if (args.includes('--complete') && pending.length) process.exitCode = 1;
}
