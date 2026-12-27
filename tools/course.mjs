import {existsSync, readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';

import {check, text, index, refs} from './records.mjs';
import {selectGoals, validateDimensions} from './dimensions.mjs';
import {progression} from './progression.mjs';
import {lessonPlan, catalogEntry} from './lesson.mjs';

export function audit({knowledge, objects, videos, dimensions = []}, {requireDesign = true} = {}) {
  const goals = index(knowledge, '知识');
  const cases = index(objects, '对象');
  validateDimensions(dimensions, knowledge, cases);
  index(videos, '视频');
  for (const item of objects) check(text(item.source), item.id + ' 缺少出处');
  const visiting = new Set(), done = new Set();
  function visit(id) {
    if (done.has(id)) return;
    check(!visiting.has(id), '循环依赖 ' + [...visiting, id].join(' → '));
    visiting.add(id);
    const goal = goals.get(id);
    check(text(goal.outcome), id + ' 缺少学习目标');
    for (const dep of refs(goal.requires, goals, id)) visit(dep);
    visiting.delete(id);
    done.add(id);
  }
  for (const id of goals.keys()) visit(id);

  const errors = [], events = [], branches = [];
  const rows = new Map(knowledge.map(g => [g.id, {...g, plan: [], reviewed: [], uses: [], lessons: []}]));
  // A future lesson cannot fill a gap in the currently reviewed sequence.
  const planned = new Set(), reviewed = new Set();
  for (const video of videos) {
    const live = video.status === 'reviewed';
    check(live || video.status === 'planned', video.id + ' 状态无效');
    check(Array.isArray(video.steps) && video.steps.length, video.id + ' 缺少段落');
    const targets = requireDesign || video.design ? lessonPlan(video, goals, dimensions) : null;
    for (const b of video.design?.branches ?? []) {
      const position = id => events.length + video.steps.findIndex(s => s.id === id);
      branches.push({video:video.id,branch:b.id,start:position(b.enter),end:position(b.resume)});
    }
    if (targets && video === videos[0] && !video.steps.some(s => s.reading))
      errors.push(video.id + ' 首集缺少原始资料带读');
    let last = -1;
    for (const [i, step] of video.steps.entries()) {
      const at = video.id + ' #' + (i + 1);
      if (live) {
        check(Number.isFinite(step.second) && step.second >= 0 && step.second > last, at + ' 成片时间缺失或顺序错误');
        last = step.second;
      }
      const place = live ? at + ' @' + last + 's' : at;
      const teach = refs(step.teach, goals, at);
      const use = refs(step.use, goals, at);
      refs(step.objects ?? [], cases, at);
      if (step.reading !== undefined) {
        for (const key of ['object','excerpt','guide','inference'])
          check(text(step.reading?.[key]), at + ' 原始资料带读缺少 ' + key);
        check(step.objects?.includes(step.reading.object), at + ' 带读原件未在本段使用');
      }
      const needs = new Set([...use, ...teach.flatMap(id => goals.get(id).requires)]);
      const event = {place,live,needs,taught:[]};
      events.push(event);
      // All inputs must be available before this step starts.
      for (const id of needs) {
        rows.get(id).uses.push(place);
        if (!planned.has(id)) errors.push(at + ' 尚未讲授 ' + id);
        else if (live && !reviewed.has(id)) errors.push(at + ' 前置仅在计划中 ' + id);
      }
      for (const id of teach) {
        if (live) check(text(step.evidence?.[id]), place + ' 缺少讲解证据 ' + id);
        const target = targets?.get(id);
        if (target) {
          rows.get(id).lessons.push({...target, place, evidence: live ? step.evidence[id] : null});
          if (target.scope === 'partial') continue;
        }
        event.taught.push(id);
        planned.add(id);
        rows.get(id).plan.push(place);
        if (live) {
          reviewed.add(id);
          rows.get(id).reviewed.push(place + ' ' + step.evidence[id]);
        }
      }
    }
  }
  const omissions = branches.map(({video,branch,start,end})=>{
    // Only report new direct gaps. A reviewed step cannot rely on a planned lesson.
    const missing = [];
    const removed = new Set(events.slice(start,end).flatMap(e=>e.taught));
    for (const goal of removed) {
      let planned=false, reviewed=false, lostReviewed=false;
      for (const [i,e] of events.entries()) {
        if (i>=start && i<end) {
          if (e.live && e.taught.includes(goal)) lostReviewed=true;
          continue;
        }
        if (i>=end && e.needs.has(goal) && (e.live ? lostReviewed&&!reviewed : !planned)) {
          missing.push({goal,place:e.place});
          break;
        }
        if (e.taught.includes(goal)) {
          planned=true;
          if (e.live) reviewed=true;
        }
      }
    }
    return {video,branch,resume:events[end].place,missing};
  });
  return {errors, rows: [...rows.values()], omissions};
}

// Start every viewing order with an empty ledger, including reviewed episodes.
export function auditTracks(data, tracks) {
  const goals = index(data.knowledge, '知识'), catalog = index(data.videos, '视频');
  index(tracks, '学科路径');
  return tracks.map(track => {
    const at = track.id;
    for (const field of ['name','scope','motivation'])
      check(text(track[field]), at + ' 缺少 ' + field);
    const core = refs(track.goals, goals, at);
    check(core.length && new Set(core).size === core.length, at + ' 目标缺失或重复');
    const videos = refs(track.videos, catalog, at).map(id => catalog.get(id));
    const {rows,errors} = audit({...data,videos});
    const needed = new Set();
    function include(id) {
      if (needed.has(id)) return;
      for (const dep of goals.get(id).requires) include(dep);
      needed.add(id);
    }
    core.forEach(include);
    const missing = rows.filter(r => needed.has(r.id) && !r.reviewed.length);
    return {id:at, name:track.name, support:[...needed].filter(id => !core.includes(id)),
      unplanned:missing.filter(r => !r.plan.length).map(r => r.id),
      pending:missing.filter(r => r.plan.length).map(r => r.id),
      unreviewed:videos.filter(v => v.status !== 'reviewed').map(v => v.id),
      errors:errors.map(e => at + ' / ' + e)};
  });
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const dir = process.argv[2];
  if (!dir || dir.startsWith('-')) throw new Error('请指定课程目录 courses/<id>');
  const load = key => JSON.parse(readFileSync(resolve(dir, key + '.json'), 'utf8'));
  const dimensions = existsSync(resolve(dir, 'dimensions.json')) ? load('dimensions') : [];
  const objects = load('objects');
  const data = {knowledge:load('knowledge'),objects,videos:load('videos'),dimensions};
  const {errors, rows: all, omissions} = audit(data);
  const tracks = existsSync(resolve(dir,'tracks.json')) ? auditTracks(data,load('tracks')) : [];
  const showTracks = process.argv.includes('--tracks');
  check(!showTracks || tracks.length, '该课程未登记独立学科路径');
  for (const t of tracks) errors.push(...t.errors);
  const incomplete = tracks.filter(t => t.unplanned.length || t.pending.length || t.unreviewed.length);
  const showPaths = process.argv.includes('--paths');
  const hasPaths = existsSync(resolve(dir, 'paths.json'));
  check(!showPaths || hasPaths, '该课程尚未建立 paths.json');
  const report = hasPaths ? progression(load('paths'), all) : {stages:[], pending:[]};
  const showCatalog=process.argv.includes('--catalog');
  const showBranches=process.argv.includes('--branches');
  const filters = process.argv.slice(3).filter(arg => !['--complete','--paths','--tracks','--catalog','--branches'].includes(arg));
  check(!showBranches||(!showCatalog&&!showTracks&&!showPaths&&!filters.length),'--branches 请单独查看默认片序');
  check(!showCatalog||(!showTracks&&!showPaths&&!filters.length),'--catalog 请与其他视图和筛选分开使用');
  check(!showTracks || (!showPaths && !filters.length), '--tracks 请与路径、学科筛选分开使用');
  check(!showPaths || !filters.length, '--paths 查看完整路径，请单独使用学科筛选');
  const rows = selectGoals(all, dimensions, objects, filters);
  if (showBranches) {
    if(!omissions.length) console.log('未登记长分支');
    for(const b of omissions) {
      console.log(b.video,b.branch,'返回',b.resume);
      for(const m of b.missing) console.log('  移除后首次缺少',m.goal,'位置',m.place);
      if(!b.missing.length) console.log('  未发现新增直接依赖缺口，复核巩固、反例或研究价值');
    }
  } else if (showCatalog) {
    if(!data.videos.length) console.log('尚未登记正式课程视频');
    for(const entry of data.videos.map(catalogEntry)){
      console.log(entry.title,'|',entry.id,entry.status,entry.artTitle?'| 作品名 '+entry.artTitle:'');
      for(const c of entry.chapters) console.log(' ',c.second===undefined?'#'+c.step:c.second+'s',c.title);
    }
  } else if (showTracks) {
    for (const t of tracks) {
      console.log(t.name, '| 跨目标前置', t.support.join('、') || '无');
      console.log('  未排课', t.unplanned.join('、') || '无', '| 已排待审目标', t.pending.join('、') || '无',
        '| 待审视频', t.unreviewed.join('、') || '无');
    }
  } else if (showPaths) {
    for (const stage of report.stages) {
      console.log(stage.name, stage.at, stage.question);
      for (const item of stage.items) console.log(' ', item.id, item.status, ...item.locations);
    }
    for (const gap of report.pending) console.log('待处理 | ' + gap);
  } else for (const r of rows) {
    console.log([r.id, r.outcome, r.plan.join('、') || '未排课', r.reviewed.join('、') || '未审', r.uses.join('、') || '未调用'].join(' | '));
    console.log('  前置 ' + (r.requires.join('、') || '无') + ' | 对象 ' + (r.objects?.join('、') || '无'));
    for (const d of dimensions) if (r.dimensions?.[d.id]?.length) console.log('  ' + d.label + ' ' + r.dimensions[d.id].join('、'));
    for (const t of r.lessons) console.log('  单集', t.place, t.depth, t.outcome,
      t.scope === 'partial' ? '局部讲解，待补 ' + t.remaining : '完整目标', t.evidence ?? '待审');
  }
  if (!all.length) console.log('知识清单尚未建立，无法评估覆盖情况。');
  else if (!rows.length) console.log('没有匹配的目标。');
  else console.log('目标 %d，已排入 %d，已审讲解 %d', rows.length, rows.filter(r => r.plan.length).length, rows.filter(r => r.reviewed.length).length);
  for (const error of errors) console.error(error);
  if (report.pending.length) console.log('全课路径待处理 %d 项，详见 --paths', report.pending.length);
  if (incomplete.length) console.log('独立学科路径尚未完成 %d 条，详见 --tracks',incomplete.length);
  if (errors.length || !rows.length || (process.argv.includes('--complete') && (incomplete.length || report.pending.length || all.some(r => !r.reviewed.length)))) process.exitCode = 1;
}
