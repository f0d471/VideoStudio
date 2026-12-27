"""Regenerate the local, searchable teaching atlas from the formal records."""
from pathlib import Path
import json,os,html
c=Path(__file__).resolve().parent.parent
root=c.parents[1]
raw=Path(os.getenv('GPU_RAW',root.parent/'Raw/AI_Infra/GPU_Architecture'))
def load(k):return json.loads((c/(k+'.json')).read_text(encoding='utf8'))
def ix(k):return {v['id']:v for v in load(k)}
goals=ix('knowledge')
units=load('curriculum/units')
tracks=ix('tracks')
videos=load('videos')
lib=load('references/library')
reviews=load('research/reviews')
needs=ix('research/needs')
findings=ix('research/findings')
escape=html.escape
def src(k):
    if k=='mesh':p=c/'research/film03/mesh.py'
    else:p=raw/lib[k]['path']
    return '<a target="_blank" rel="noopener" href="'+escape(p.as_uri())+'">'+escape(k)+'</a>'
def jump(k):return f'<a href="#g-{k}">{k}</a>'
def link(k):return ' · '.join(map(jump,k)) or '入门'
def row(k):
    x=goals[k]
    r=x['reading']
    courses=[v['id'] for v in videos if any(t['id']==k for t in v['design']['targets'])]
    refs=[r['object'],*x.get('supplement',[])]
    test=needs['task-'+k]
    a,b=(x['assessment'],x['pass']) if 'pass' in x else (test['task'],test['test'])
    claims=[findings[f]['claim'] for v in reviews if k in v.get('goals',[]) for f in v['findings']]
    return f"""<article id="g-{k}" data-track="{x['track']}"><small>{tracks[x['track']]['name']}　/　{x['dimensions']['depth'][0]}　/　{'、'.join(courses) or '待排集'}　 ·　{k}</small>
<h3>{escape(x['outcome'])}</h3>前置　{link(x['requires'])}<br>原件　{src(refs[0])}　{escape(r['location'])}　{' '.join(src(i) for i in refs[1:])}
<details><summary>依据与验收</summary>{'<br>'.join(map(escape,claims))}<p>题目　{escape(a)}</p><p>核对　{escape(b)}</p></details></article>"""
head="""<!doctype html><html lang="zh"><meta charset="utf-8"><title>GPU 体系结构 · 学习地图</title>
<style>body{max-width:1080px;margin:auto;padding:4vw;background:#f6f6f2;color:#162837;font:17px/1.75 system-ui,'Microsoft YaHei'}a,summary{color:#005d75;cursor:pointer}nav{display:grid;grid-template-columns:repeat(auto-fit,minmax(215px,1fr));gap:8px}header{position:sticky;top:0;background:#f6f6f2;padding:12px 0}input,select{font:inherit;max-width:44%;padding:6px}article{border-top:1px solid #cad6d9;padding:18px 0}h3{margin:5px 0}h2{margin-top:45px}small{color:#536b75}article,section{scroll-margin-top:100px}:target{background:#fff1be}summary{width:fit-content}details{padding:6px 0}section>p{max-width:850px}b{color:#963c22}</style>
<h1>GPU 体系结构 · 学习地图</h1><p>选择学科可筛选主责目标，点击前置可跨学科追溯。原件链接指向本机资料库，网页快照可能缺图。</p>"""
page=[head]
for player in sorted((root/'out/gpu/lessons').glob('*/index.html')):
    if player.with_name(player.parent.name.upper()+'-review.mp4').is_file():
        page.append(f'<a href="lessons/{escape(player.parent.name)}/index.html">本机审阅 · {escape(player.parent.name.upper())}</a>　')
page.append('<nav>')
for u in units:page.append(f'<a href="#{u["id"]}">{u["id"][1:]}　{u["name"]}</a>')
page.append('</nav><header><select id="track"><option value="">全部学科</option>'+''.join(f'<option value="{k}">{t["name"]}</option>' for k,t in tracks.items())+'</select> <input type="search" placeholder="搜索概念、出处或验收题" id="q"> <span id="count"></span></header>')
for i,u in enumerate(units,1):
    page.append(f'<section id="{u["id"]}"><h2>{i:02d}　{u["name"]}</h2><b>{u["question"]}</b><p>{u["sequence"]}</p><p>单元验收　{u["evidence"]}</p>')
    if i==1:
        for j,v in enumerate(videos,1):
            d=v['design']
            page.append(f'<details><summary>EP{j:02d}　{d["title"]}</summary>{d["question"]}<p>{d["mechanism"]}</p>{d["boundary"]}<p>迁移　{d["transfer"]}</p></details>')
    page.extend(map(row,u['goals']))
    page.append('</section>')
page.append('<h2>资料反查</h2>')
for k,v in sorted(lib.items()):
    used=[i for i,g in goals.items() if k in [g['reading']['object'],*g.get('supplement',[])]]
    page.append(f'<div>{src(k)}　{link(used) if used else "候选，未分配到主读或扩读"}</div>')
page.append("""<script>
const q=document.querySelector('#q'), track=document.querySelector('#track');
function filter(){let n=0;for(let a of document.querySelectorAll('article')){
a.hidden=!!((track.value&&track.value!==a.dataset.track)||!a.textContent.toLowerCase().includes(q.value.trim().toLowerCase()));if(!a.hidden)n++}
for(let s of document.querySelectorAll('section'))s.hidden=!s.querySelector('article:not([hidden])');
document.querySelector('#count').textContent=n+' 项'}
track.onchange=q.oninput=filter;filter();
document.addEventListener('click',e=>{if(e.target.closest('a[href^="#"]')){q.value=track.value='';filter()}})
</script></html>""")
p=root/'out/gpu/atlas.html'
p.parent.mkdir(parents=True,exist_ok=True)
p.write_text('\n'.join(page),encoding='utf8')
print(p)
