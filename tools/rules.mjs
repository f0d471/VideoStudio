import {existsSync, readFileSync} from 'node:fs';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {check, index, text} from './records.mjs';

const axes = ['type','subject','course','capability','work','scene','profile'];
const levels = ['强制约束','默认方案','艺术偏好','研究假设'];

function validateScope(scope, where) {
  check(scope && typeof scope === 'object' && !Array.isArray(scope), where + ' 缺少范围');
  for (const [axis, value] of Object.entries(scope)) {
    check(axes.includes(axis), where + ' 未知维度 ' + axis);
    const values = ['subject','capability'].includes(axis) ? value : [value];
    check(Array.isArray(values) && values.length && values.every(v => text(v) && /^[a-z0-9_-]+$/.test(v)),
      where + ' 无效范围 ' + axis);
  }
  check(!scope.scene || scope.work, where + ' 场景必须指明作品');
}

export function selectRules(rules, context) {
  validateScope(context,'作品');
  check(context.type,'作品缺少 type');
  index(rules,'规范');
  return rules.filter(r => {
    validateScope(r.when,r.id);
    check(levels.includes(r.level),r.id + ' 无效强度');
    const state = Object.hasOwn(r,'state') ? r.state : '采用';
    check(['试验','候选','采用','暂停','归档'].includes(state),r.id + ' 无效状态');
    if (state==='试验'||state==='候选')
      check(r.level!=='强制约束',r.id+' 实验经验不能强制执行');
    if (state==='暂停'||state==='归档')
      check(text(r.history),r.id+' 缺少退出原因与历史依据');
    for (const key of ['requirement','reason','source','boundary','verify','review','evidence'])
      check(text(r[key]),r.id + ' 缺少 ' + key);
    return state!=='暂停' && state!=='归档' && Object.entries(r.when).every(([axis,value]) => Array.isArray(value)
      ? value.every(v => context[axis]?.includes(v)) : context[axis] === value);
  });
}

export function applicable(context) {
  validateScope(context,'作品');
  const read = path => JSON.parse(readFileSync(path, 'utf8'));
  const rules = read(new URL('../docs/rules.json',import.meta.url));
  if (context.course) {
    const dir = fileURLToPath(new URL('../courses/' + context.course + '/',import.meta.url));
    check(existsSync(dir),'未找到课程 ' + context.course);
    const file = new URL('../courses/' + context.course + '/rules.json',import.meta.url);
    if (existsSync(file)) {
      const local = read(file);
      for (const r of local) check(r.when?.course === context.course, r.id + ' 课程范围不符');
      rules.push(...local);
    }
  }
  return selectRules(rules,context);
}

if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) {
  const context = Object.create(null);
  for (const arg of process.argv.slice(2)) {
    const [axis,value,...extra] = arg.split('=');
    check(value && !extra.length && !Object.hasOwn(context,axis),'请按维度填写一次 key=value，收到 ' + arg);
    context[axis] = ['subject','capability'].includes(axis) ? value.split(',') : value;
  }
  console.log('本次选取条件',JSON.stringify(context));
  for (const r of applicable(context)) {
    console.log(r.id,r.level,r.state ?? '采用',r.requirement);
    console.log('  核验',r.verify,'| 边界',r.boundary,'| 依据',r.source);
  }
}
