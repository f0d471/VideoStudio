import {readFileSync} from 'node:fs';
import {resolve} from 'node:path';
import {pathToFileURL} from 'node:url';
import {check, index, text} from './records.mjs';

// One observation per attempt. No mastery score or course coverage update.
export function reportTrials(knowledge, attempts) {
  const goals = index(knowledge, '知识');
  const rows = index(attempts, '试学');
  const lines = [];
  for (const [id, a] of rows) {
    check(goals.has(a.goal), id + ' 未知目标 ' + a.goal);
    check(['理解','工程','迁移'].includes(a.kind), id + ' 任务类别无效');
    check(['独立','提示','示范后'].includes(a.support), id + ' 缺少有效帮助程度');
    check(['达到','未达到','待判断'].includes(a.result), id + ' 结果无效');
    const required = ['participant','version','task','criterion','observation'];
    if (a.kind === '工程') required.push('artifact');
    if (a.kind === '迁移') required.push('change');
    for (const key of required) check(text(a[key]), id + ' 缺少 ' + key);
    lines.push([id,a.version,a.goal,a.kind,a.support,a.result].join(' | '));
  }
  return lines.length ? lines : ['未提供试学记录，学习效果未知'];
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const [, , course, path] = process.argv;
  if (!course || course.startsWith('-')) throw new Error('请指定课程目录 courses/<id>');
  const read = file => JSON.parse(readFileSync(file, 'utf8'));
  for (const line of reportTrials(read(resolve(course,'knowledge.json')), path ? read(path) : []))
    console.log(line);
}
