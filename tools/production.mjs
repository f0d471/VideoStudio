import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {check, index, refs, text} from './records.mjs';

export function sampleBoundary(frame, numerator, denominator, rate) {
  check([frame, numerator, denominator, rate].every(Number.isSafeInteger) &&
    frame >= 0 && numerator > 0 && denominator > 0 && rate > 0, '时间参数无效');
  return BigInt(frame) * BigInt(denominator) * BigInt(rate) / BigInt(numerator);
}

export function plan(tasks, changes = []) {
  const byId = index(tasks, '制作任务');
  check(byId.size, '制作计划为空');
  const affected = new Set(refs(changes, byId, '变更'));
  const visiting = new Set(), done = new Set(), result = [];
  function visit(id) {
    if (done.has(id)) return;
    check(!visiting.has(id), '循环依赖 ' + id);
    visiting.add(id);
    const task = byId.get(id);
    check(text(task.tool), id + ' 缺少工具或职责');
    for (const dep of refs(task.requires, byId, id)) visit(dep);
    if (!changes.length || affected.has(id) || task.requires.some(dep => affected.has(dep))) {
      affected.add(id);
      result.push(task);
    }
    visiting.delete(id);
    done.add(id);
  }
  for (const id of byId.keys()) visit(id);
  return result;
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [file, ...changes] = process.argv.slice(2);
  const tasks = JSON.parse(readFileSync(file, 'utf8'));
  for (const task of plan(tasks, changes)) console.log(task.id + ' | ' + task.tool);
}
