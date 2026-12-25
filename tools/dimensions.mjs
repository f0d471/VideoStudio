import {check, index, refs, text} from './records.mjs';

export function validateDimensions(dimensions, knowledge, objects) {
  const axes = index(dimensions, '维度');
  for (const axis of dimensions) {
    const {values, id} = axis;
    check(id !== 'object' && text(axis.label), id + ' 维度名称无效');
    check(Array.isArray(values) && values.length && values.every(text) &&
      new Set(values).size === values.length, id + ' 分类缺失或重复');
  }
  for (const goal of knowledge) {
    refs(goal.objects ?? [], objects, goal.id);
    const tags = goal.dimensions ?? {};
    refs(Object.keys(tags), axes, goal.id);
    for (const axis of dimensions) {
      const selected = tags[axis.id] ?? [];
      const at = goal.id + ' ' + axis.label;
      check(Array.isArray(selected) && (!axis.required || selected.length), at + ' 缺少分类');
      check(!axis.single || selected.length <= 1, at + ' 只能选一项');
      check(new Set(selected).size === selected.length, at + ' 分类重复');
      for (const value of selected) check(axis.values.includes(value), at + ' 未定义 ' + value);
    }
  }
}

// Filter after auditing the entire sequence. A prerequisite can live outside the selection.
export function selectGoals(rows, dimensions, objects, filters) {
  const allowed = new Map(dimensions.map(d => [d.id, d.values]));
  allowed.set('object', objects.map(o => o.id));
  for (const filter of filters) {
    const split = filter.indexOf('=');
    const key = filter.slice(0, split), value = filter.slice(split + 1);
    check(split > 0 && allowed.get(key)?.includes(value), '筛选条件无效 ' + filter);
    rows = rows.filter(r => (key === 'object' ? r.objects : r.dimensions?.[key])?.includes(value));
  }
  return rows;
}
