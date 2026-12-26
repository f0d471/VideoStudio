import {execFileSync} from 'node:child_process';
import {existsSync, readFileSync, readdirSync} from 'node:fs';
import {isDeepStrictEqual} from 'node:util';
import {fileURLToPath, pathToFileURL} from 'node:url';
import {selectRules} from './rules.mjs';
import {check} from './records.mjs';

// 同时核对未被当前选题选中的规则。状态缺省值兼容早期索引。
export function changes(before, after) {
  const collect = rows => {
    selectRules(rows,{type:'audit'});
    return new Map(rows.map(r=>[r.id,{state:'采用',...r}]));
  };
  const a=collect(before), b=collect(after);
  const result=[];
  for (const id of new Set([...a.keys(),...b.keys()])) {
    const old=a.get(id), next=b.get(id);
    if (isDeepStrictEqual(old,next)) continue;
    const fields=Object.keys({...old,...next}).filter(k=>!isDeepStrictEqual(old?.[k],next?.[k]));
    const hard=[old,next].some(r=>r?.level==='强制约束');
    const review=hard && fields.some(k=>!['evidence','review','history'].includes(k));
    result.push({id,review,detail:!old?'新增':!next?'删除':fields.join('、')});
  }
  return result;
}

if (process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href) {
  const cwd=fileURLToPath(new URL('../',import.meta.url));
  const base=process.argv[2] ?? 'dd4134f28530f9244c096157430a9247b4218e6d';
  check(/^[a-f0-9]{7,40}$/.test(base),'请输入已核对的基线提交哈希');
  const git=(...args)=>execFileSync('git',args,{cwd,encoding:'utf8'});
  const files=git('ls-tree','-r','--name-only',base).split(/\r?\n/)
    .filter(p=>/^(docs|courses\/[^/]+)\/rules\.json$/.test(p));
  check(files.includes('docs/rules.json'),'基线缺少共享规范');
  const current=['docs/rules.json',...readdirSync(cwd+'courses').map(d=>'courses/'+d+'/rules.json')
    .filter(p=>existsSync(cwd+p))];
  const load=(paths,read)=>paths.flatMap(path=>JSON.parse(read(path)).map(r=>({...r,path})));
  const delta=changes(load(files,p=>git('show',base+':'+p)),load(current,p=>readFileSync(cwd+p,'utf8')));
  for (const d of delta) console.log(d.review?'需确认':'复核',d.id,d.detail);
  console.log('对照',base,'变动',delta.length,'待确认',delta.filter(d=>d.review).length);
  if(delta.some(d=>d.review)) process.exitCode=1;
}
