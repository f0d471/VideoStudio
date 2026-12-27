import {existsSync, readFileSync, readdirSync, writeFileSync, mkdirSync} from 'node:fs';
import {dirname,join,resolve} from 'node:path';
import {fileURLToPath,pathToFileURL} from 'node:url';

const escape = s=>s.replaceAll('&','&amp;').replaceAll('<','&lt;').replaceAll('>','&gt;').replaceAll('"','&quot;');
const dirs = root=>existsSync(root) ? readdirSync(root,{withFileTypes:true}).filter(e=>e.isDirectory()).map(e=>e.name).sort() : [];

export function gallery(root) {
  const sections=[];
  for(const id of dirs(root)) {
    for(const [kind,label] of [['lessons','正式作品'],['research','研究与样片']]) {
      const items=[];
      for(const name of dirs(join(root,id,kind))) {
        const file=join(root,id,kind,name,'index.html');
        if(!existsSync(file)) continue;
        const html=readFileSync(file,'utf8');
        const markup=html.replace(/(<script\b[^>]*>)[\s\S]*?<\/script>/gi,"$1");
        for(const tag of markup.matchAll(/<(?:a|video|audio|img|source|track|script|link)\s[^>]*>/gi)){
          for(const m of tag[0].matchAll(/\s(?:href|src|poster)\s*=\s*(?:"([^"]+)"|'([^']+)'|([^\s>]+))/gi)){
            const ref=(m[1]??m[2]??m[3]).split(/[?#]/)[0];
            if(!ref || /^(?:[a-z]+:|\/\/)/i.test(ref)) continue;
            if(!existsSync(resolve(dirname(file),decodeURIComponent(ref)))) throw Error(file+' 缺少 '+ref);
          }
        }
        const title=html.match(/<title>([^<]+)<\/title>/i)?.[1]??name;
        const path=[id,kind,name,'index.html'].map(encodeURIComponent).join('/');
        items.push('<li><a href="'+path+'"><small>'+escape(name)+'</small>'+escape(title)+'</a></li>');
      }
      if(items.length)sections.push('<section><h2>'+escape(id)+'　/　'+label+'</h2><ul>'+items.join('')+'</ul></section>');
    }
  }
  return '<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>VideoStudio · 作品索引</title><style>body{margin:7vh auto;padding:0 6%;max-width:920px;background:#f7f6f2;color:#192f39;font:18px/1.6 system-ui}h1{letter-spacing:-2px;font-size:44px}h2,small{font:15px monospace;color:#46616c;text-transform:uppercase}section{margin:3em 0}ul{padding:0;list-style:none}li{border-top:1px solid #c9d1d1}a{display:block;color:inherit;text-decoration:none;padding:1em 0}small{display:inline-block;min-width:7em}a:hover{color:#1466a0}</style><h1>VideoStudio</h1>'+(sections.join('')||'尚未生成审阅页。')+'</html>';
}

if(process.argv[1] && import.meta.url===pathToFileURL(process.argv[1]).href){
  const root=fileURLToPath(new URL('../out/',import.meta.url));
  mkdirSync(root,{recursive:true});
  const html=gallery(root);
  writeFileSync(join(root,'index.html'),html);
  console.log(join(root,'index.html'),html.split('<li>').length-1,'项');
}
