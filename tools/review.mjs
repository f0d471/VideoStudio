import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {check,index,text} from './records.mjs';
import {plan} from './production.mjs';
import {applicable} from './rules.mjs';

// Review evidence belongs to a task revision. Invalidate downstream results
// even if only the upstream revision was changed.
export function review({context,mode,tasks,checks},changes=[]) {
  check(['experiment','release'].includes(mode),'请声明 experiment 或 release');
  const rules=applicable(context);
  const order=plan(tasks);
  const affected=new Set(changes.length ? plan(tasks,changes).map(t=>t.id) : []);
  const byTask=index(tasks,'任务');
  index(checks,'检查');
  check(checks.length,'没有检查项');
  for(const c of checks) {
    check(byTask.has(c.task),c.id+' 未知任务 '+c.task);
    check(['normal','high'].includes(c.risk),c.id+' 缺少风险等级');
    for(const key of ['proves','limit','fix']) check(text(c[key]),c.id+' 缺少 '+key);
    if(c.rule) check(rules.some(r=>r.id===c.rule&&r.level==='强制约束'),c.id+' 仅能绑定适用的强制规则 '+c.rule);
  }
  const missing=rules.filter(r=>r.level==='强制约束'&&!checks.some(c=>c.rule===r.id));
  const blocked=new Set(),rows=[],versions=new Map();
  for(const t of order) {
    check(text(t.revision),t.id+' 缺少版本');
    const inputs=Object.assign({},...t.requires.map(id=>versions.get(id)));
    versions.set(t.id,{...inputs,[t.id]:t.revision});
    const upstream=t.requires.filter(id=>blocked.has(id));
    const related=checks.filter(c=>c.task===t.id);
    if(!related.length) {
      blocked.add(t.id);
      rows.push({task:t.id,status:'缺检查',fix:'登记相关检查或合并任务'});
    }
    for(const c of related) {
      const r=c.result;
      if(r) check(['pass','fail'].includes(r.status)&&text(r.evidence)&&text(r.revision),
        c.id+' 结果缺少状态、证据或版本');
      const stale=r && (r.revision!==t.revision ||
        Object.entries(inputs).some(([id,v])=>r.inputs?.[id]!==v) ||
        Object.keys(r.inputs??{}).some(id=>!Object.hasOwn(inputs,id)));
      const status=affected.has(t.id) ? '需复验'
        : upstream.length ? '等待上游' : stale ? '需复验' : !r ? '未验'
        : r.status==='fail' ? '失败'
        : c.risk==='high'&&(!text(r.reviewer)||!text(r.crosscheck)) ? '待独立核验' : '通过';
      if(status!=='通过') blocked.add(t.id);
      rows.push({...c,stage:t.tool,revision:t.revision,inputs,status,upstream});
    }
  }
  const ready=!blocked.size&&!missing.length;
  return {context,mode,rows,missing:missing.map(r=>r.id),ready,
    conclusion:mode==='experiment'?'仅供实验复查':ready?'登记项通过，待交付确认':'暂缓交付'};
}

if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href) {
  const [file,...changes]=process.argv.slice(2);
  const report=review(JSON.parse(readFileSync(file,'utf8')),changes);
  console.log(JSON.stringify(report,null,2));
  if(report.mode==='release'&&!report.ready) process.exitCode=1;
}
