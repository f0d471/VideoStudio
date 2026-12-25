import {check, text, index, refs} from './records.mjs';

// A path groups obligations. Only requires and the actual video sequence set prerequisites.
export function progression(paths, rows) {
  index(paths, '学习路径');
  const goals = index(rows, '目标'), covered = new Set(), pending = [], stages = [];
  for (const path of paths) {
    check(text(path.name), path.id + ' 缺少路径名称');
    index(path.stages, path.id);
    check(path.stages.length, path.id + ' 缺少阶段');
    const seen = new Set();
    for (const stage of path.stages) {
      const at = path.id + '/' + stage.id;
      check(text(stage.question), at + ' 缺少问题');
      const ids = refs(stage.goals, goals, at);
      check(ids.length || text(stage.gap), at + ' 缺少目标或待研究问题');
      if (stage.gap !== undefined) {
        check(text(stage.gap), at + ' 待研究问题为空');
        pending.push(at + ' 待研究 ' + stage.gap);
      }
      const items = ids.map(id => {
        check(!seen.has(id), at + ' 重复抵扣 ' + id);
        seen.add(id);
        covered.add(id);
        const {plan, reviewed} = goals.get(id);
        return {id, status: reviewed.length ? '已审讲解' : plan.length ? '已排待审' : '未排课',
          locations: reviewed.length ? reviewed : plan};
      });
      stages.push({at, name:path.name, question:stage.question, items});
    }
  }
  for (const id of goals.keys()) if (!covered.has(id)) pending.push(id + ' 未归入学习路径');
  return {stages, pending};
}
