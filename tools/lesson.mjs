import {check, text, index, refs} from './records.mjs';

// Long prerequisite excursions use stable step IDs, independent of edit times.
function checkBranches(video, targets) {
  const {branches} = video.design;
  if (branches === undefined) return;
  const label = video.id + ' 长分支';
  index(branches, label);
  if (!branches.length) return;
  const steps = video.steps;
  index(steps, label + ' 段落');
  const positions = new Map(steps.map((s,i) => [s.id,i]));
  const ranges = [];
  for (const b of branches) {
    const at = label + ' ' + b.id;
    for (const key of ['enter','resume','object','entryLine','returnLine','focus','apply'])
      check(text(b[key]), at + ' 缺少 ' + key);
    const start = positions.get(b.enter), end = positions.get(b.resume);
    check(start < end, at + ' 进入或返回位置无效');
    for (const [left,right] of ranges)
      check(end <= left || right <= start || (start > left && end < right) ||
        (left > start && right < end), at + ' 返回顺序交叉或边界重合');
    ranges.push([start,end]);
    const learned = new Set(steps.slice(start,end).flatMap(s => s.teach));
    check(targets.has(b.goal) && learned.has(b.goal), at + ' 分支内未讲授 ' + b.goal);
    check(steps[end].use?.includes(b.goal), at + ' 返回时未使用 ' + b.goal);
  }
}

// Catalog entries do not request on-screen graphics.
export function catalogEntry(video) {
  const {id,design,artTitle,status,steps}=video;
  check(text(design?.title),id+' 教学设计书缺少 title');
  if(artTitle!==undefined) check(text(artTitle),id+' 无效 artTitle');
  const chapters=[];
  for(const [i,step] of steps.entries()){
    if(step.chapterTitle===undefined) continue;
    check(text(step.chapterTitle),id+' #'+(i+1)+' 无效 chapterTitle');
    const chapter={title:step.chapterTitle,step:i+1};
    if(status==='reviewed') chapter.second=step.second;
    chapters.push(chapter);
  }
  return {id,status,title:design.title,artTitle,chapters};
}

// A local assessment can cover only part of a course outcome.
export function lessonPlan(video, goals, dimensions) {
  const d = video.design, at = video.id + ' 教学设计书';
  check(d, at + ' 缺失');
  catalogEntry(video);
  for (const field of ['topic','question','mechanism','boundary'])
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
  checkBranches(video, targets);
  return targets;
}
