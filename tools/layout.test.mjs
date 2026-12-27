import test from 'node:test';
import assert from 'node:assert/strict';
import {existsSync,mkdirSync,mkdtempSync,readFileSync,writeFileSync,rmSync,readdirSync} from 'node:fs';
import {resolve,join,dirname,relative,sep} from 'node:path';
import {tmpdir} from 'node:os';
import {gallery} from './gallery.mjs';

test('审阅索引分开课程、研究和归档，拒绝遗漏静态海报',t=>{
  const dir=mkdtempSync(join(tmpdir(),'vs-index-'));
  t.after(()=>rmSync(dir,{recursive:true,force:true}));
  for(const group of ['lessons','research','archive']){
    const work=join(dir,'example',group,'one');
    mkdirSync(work,{recursive:true});
    writeFileSync(join(work,'index.html'),'<title>Example</title><video poster="shot.jpg"></video>');
    if(group!=='lessons')writeFileSync(join(work,'shot.jpg'),'');
  }
  assert.throws(()=>gallery(dir),/shot.jpg/);
  writeFileSync(join(dir,'example/lessons/one/shot.jpg'),'');
  const html=gallery(dir);
  assert.equal(html.match(/<li>/g).length,2);
  assert.doesNotMatch(html,/archive/);
});

test('文档相对链接可解析，外部原件与本机输出另验',()=>{
  const root=resolve(import.meta.dirname,'..');
  const files=['README.md','AGENTS.md'];
  function walk(dir){
    for(const item of readdirSync(join(root,dir),{withFileTypes:true})){
      if(item.name==='node_modules'||item.name.startsWith('.')) continue;
      const path=join(dir,item.name);
      if(item.isDirectory()) walk(path);
      else if(path.endsWith('.md')) files.push(path);
    }
  }
  walk('docs');
  const modules=existsSync(join(root,'courses'));
  if(modules)walk('courses');
  const broken=[];
  for(const file of files){
    const text=readFileSync(join(root,file),'utf8');
    for(const [,url] of text.matchAll(/\]\(([^)#\n]+)/g)){
      if(/^(https?:|mailto:)/.test(url))continue;
      const dest=resolve(root,dirname(file),decodeURIComponent(url));
      const top=relative(root,dest).split(sep)[0];
      if(['out','assets','..'].includes(top)||(!modules&&top==='courses'))continue;
      if(!existsSync(dest))broken.push(file+' → '+url);
    }
  }
  assert.deepEqual(broken,[]);
});
