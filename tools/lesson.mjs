import {check, text, index, refs} from './records.mjs';

// A local assessment can cover only part of a course outcome.
export function lessonPlan(video, goals, dimensions) {
  const d = video.design, at = video.id + ' 教学设计书';
  check(d, at + ' 缺失');
  for (const field of ['title','topic','question','mechanism','boundary'])
    check(text(d[field]), at + ' 缺少 ' + field);
  const targets = index(d.targets, at + ' 目标');
  check(targets.has(d.main), at + ' 未指定本集主要目标');
  const taught = new Set(video.steps.flatMap(s => s.teach));
  refs([...targets.keys()], goals, at);
  const levels = dimensions.find(d => d.id === 'depth')?.values;
  for (const [id,t] of targets) {
    const where = at + ' ' + id;
    check(taught.has(id), where + ' 未安排讲解');
    for (const field of ['depth','outcome','task','pass','source'])
      check(text(t[field]), where + ' 缺少 ' + field);
    check(!levels || levels.includes(t.depth), where + ' 深度未定义');
    const required = goals.get(id).dimensions?.depth?.[0];
    check(['partial','full'].includes(t.scope), where + ' 未声明覆盖范围');
    if (t.scope === 'partial') check(text(t.remaining), where + ' 缺少后续责任');
    else check(!required || t.depth === required, where + ' 深度与全课要求不符');
  }
  for (const id of taught) check(targets.has(id), at + ' 漏列讲授目标 ' + id);
  return targets;
}
