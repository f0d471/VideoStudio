from deliver import *
import html
def fmt(f):return '%02d:%02d'%(f//1440,(f//24)%60)
def button(f,s):
 return f'<button data-start="{f/24:.6f}"><time>{fmt(f)}</time><span>{html.escape(s)}</span></button>'
nav='';lines=''
for k,i,s,b,l,n,h in cues:
 if not i and (k in chapters or k=='return'):
  nav+=button(b,chapters[k if k!='return' else 'return_'])
 lines+=button(b+l-2,s)
(out/'index.html').write_text("""<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>计算任务与处理器</title><style>
*{box-sizing:border-box}body{margin:0;background:#10232c;color:#f6f4ea;font:16px "Microsoft Yahei",sans-serif}
main{padding:3vw;max-width:2080px;margin:auto}h1{font-size:clamp(22px,2vw,44px);letter-spacing:.04em;margin:0 0 2vw}small{font:600 15px monospace;color:#8cdbc6;display:block;margin-bottom:8px}
article{display:grid;grid-template-columns:minmax(0,1fr) minmax(315px,24%);gap:2vw}video{width:100%;background:#07151d}
button{font:inherit;border:0;display:flex;align-items:baseline;text-align:left;padding:11px 8px;color:#cee0e6;background:none;cursor:pointer;line-height:1.65;border-radius:5px}time{font:14px monospace;color:#8cdbc6;margin-right:15px}button:hover,.on{background:#24424c;color:white}nav{display:flex;border-bottom:1px solid #36525d;margin-bottom:10px}nav .on{color:#ffce72}section{overflow:auto;max-height:42vw;scrollbar-color:#46717c transparent}section button{width:100%}a{color:#94e3d2;text-decoration:none;margin-right:2em;display:inline-block;padding:18px 0}
@media(max-width:950px){article{display:block}section{max-height:50vh}}</style>
<main><small>GPU 体系结构　/　01</small><h1>计算任务与处理器</h1><article><div><video src="EP01-review.mp4" controls playsinline preload="metadata" poster="海岛.jpg"></video><a href="EP01-review.mp4">打开原片</a><a href="EP01.srt">字幕文件</a></div>
<aside><nav><button class="on">章节</button><button>旁白</button></nav><section>"""+nav+'</section><section hidden>'+lines+"""</section></aside></article></main>
<script>
const v=document.querySelector('video'),lists=[...document.querySelectorAll('section')],tabs=[...document.querySelectorAll('nav button')];
tabs.forEach((b,i)=>b.onclick=()=>{lists.forEach((l,j)=>{l.hidden=i!==j;tabs[j].classList.toggle('on',i===j)});lists[i].querySelector('.on')?.scrollIntoView({block:'nearest'})});
for(const l of lists){const buttons=[...l.children];for(const b of buttons)b.onclick=()=>{v.currentTime=Number(b.dataset.start);v.play()};
v.addEventListener('timeupdate',()=>{const b=buttons.filter(x=>Number(x.dataset.start)<=v.currentTime+.001).at(-1);if(b&&!b.classList.contains('on')){l.querySelector('.on')?.classList.remove('on');b.classList.add('on');if(!l.hidden&&!l.matches(':hover'))l.scrollTop=b.offsetTop-l.offsetTop-l.clientHeight*.32}})}
</script></html>""",'utf8')
for a,n in [(3,'海岛'),(123,'旧清单'),(189,'表面标记'),(358,'编号'),(378,'程序'),(562,'亮度')]:
 sp.run(['ffmpeg','-v','error','-y','-ss',str(a),'-i',str(out/'EP01-review.mp4'),'-frames:v','1','-q:v','2',str(out/(n+'.jpg'))],check=True)
