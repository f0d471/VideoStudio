import {existsSync} from 'node:fs';
import {readFileSync} from 'node:fs';
import {pathToFileURL} from 'node:url';
import {applicable} from './rules.mjs';
import {check,index,text} from './records.mjs';

const cues = [
  ['预设情绪',/答案可能和你想象|真正有意思的|反常的选择/],
  ['检查限定是否解释了具体条件',/需要特别注意|并不代表|并不意味着|为了避免误解/],
  ['检查是否在讲制作过程',/知识节点|认知目标|回到主线|建立.{0,4}直觉/],
  ['检查是否讲明后果',/请记住|这一点非常重要/]
];
const signals = [
  ['数值或单位', /[+-]?\d+(?:\.\d+)?(?:\s*(?:[kMGT]?Hz|[μunm]?s|[KMGT]?B|%|纳秒|毫秒|秒|次|位|字节))?|[零一二三四五六七八九十百千万亿两点]+(?:纳秒|毫秒|秒|次|位|字节|倍)/g],
  ['条件或断言强度', /只有|只要|如果|通常|可能|必然|一定|至少|至多|必须|不能|不一定|仅当|总是|始终/g]
];

function draft(rows) {
  const map=index(rows,'讲稿');
  check(map.size,'讲稿为空');
  for(const r of rows){
    check(text(r.text)&&['original','quote','code','identifier'].includes(r.kind),r.id+' 缺少正文或来源类型');
    if(r.kind!=='original') check(text(r.source),r.id+' 缺少原件位置');
    if(r.keep!==undefined) check(Array.isArray(r.keep)&&r.keep.every(k=>text(k)&&r.text.includes(k)),r.id+' 保护片段与原文不符');
  }
  return map;
}

export function inspect(context,rows,before){
  const rules=applicable(context);
  const current=draft(rows), prior=before===undefined?null:draft(before);
  const findings=[];
  const add=(id,level,reason)=>findings.push({id,level,reason});
  const path=context.course&&new URL('../courses/'+context.course+'/terms.json',import.meta.url);
  const terms=path&&existsSync(path)?JSON.parse(readFileSync(path,'utf8')):{};
  const exclusions=rules.filter(r=>r.level==='强制约束').flatMap(r=>
    (terms[r.id]??[]).map(term=>[r.id,term]));
  if(prior){
    for(const id of prior.keys()) if(!current.has(id)) add(id,'复核','段落删除或改名');
    const shared=m=>[...m.keys()].filter(k=>prior.has(k)&&current.has(k));
    if(JSON.stringify(shared(prior))!==JSON.stringify(shared(current))) add('*','复核','段落顺序变化');
  }
  for(const r of rows){
    const {id,kind,text:line}=r;
    if(kind==='original'){
      for(const [rule,term] of exclusions) if(line.includes(term)) add(id,'阻断',rule+' '+term);
      for(const [label,re] of cues) if(re.test(line)) add(id,'提示',label);
    }
    if(!prior) continue;
    const old=prior.get(id);
    if(!old){add(id,'复核','新增段落');continue;}
    if(old.kind!==kind||old.source!==r.source) add(id,'复核','来源变化');
    if(old.text===line) continue;
    add(id,'复核',kind==='original'?'逐句核对对象、因果、时序和适用范围':'对照原件核实改动');
    for(const k of old.keep??[]) if(!line.includes(k)) add(id,'复核','原稿保护片段变化 '+k);
    for(const [label,re] of signals){
      const a=old.text.match(re)??[],b=line.match(re)??[];
      if(JSON.stringify(a)!==JSON.stringify(b)) add(id,'复核',label+' '+a.join('、')+' → '+b.join('、'));
    }
  }
  return findings;
}

export function parseScript(s){
  return s.trim().split(/\r?\n/).map(line=>{
    const [id,body,...extra]=line.split('|');
    check(body&&!extra.length,'无法读取镜头 '+id);
    return {id,kind:'original',text:body};
  });
}

if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
  const [path,base,...rest]=process.argv.slice(2);
  check(path&&!rest.length,'node tools/language.mjs 新稿.json [原稿.json]');
  const read=file=>{
    const s=readFileSync(file,'utf8');
    if(file.endsWith('.txt')) return {context:{type:'experiment',capability:['zh-narration']},rows:parseScript(s)};
    const data=JSON.parse(s);
    check(Array.isArray(data?.rows)&&data.context?.capability?.includes('zh-narration'),file+' 缺少 rows 或 zh-narration');
    applicable(data.context);
    return data;
  };
  const {context,rows}=read(path),old=base?read(base):undefined;
  const result=inspect(context,rows,old?.rows);
  if(old&&JSON.stringify(old.context)!==JSON.stringify(context)) result.push({id:'*',level:'复核',reason:'适用范围变化'});
  console.log(context,rows.length+' 段',old?'双稿对照':'单稿扫描，未比较技术信息');
  for(const f of result) console.log(f.level,f.id,f.reason);
  console.log('阻断',result.filter(f=>f.level==='阻断').length,'复核',result.filter(f=>f.level==='复核').length,'提示',result.filter(f=>f.level==='提示').length);
  if(result.some(f=>f.level==='阻断')) process.exitCode=1;
}
