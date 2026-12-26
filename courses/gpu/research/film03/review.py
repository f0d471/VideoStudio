from qa import *
from html import escape
qc=json.loads((out/'qc.json').read_text())
labels=dict(zip(list(films)+arts,[*titles.values(),'像素码头','三维输送线','队列图','逐拍信号','混合视图','定义','现象','设计需求','先预测','连续移镜','直接切换','落日货港','潮汐阵列','基向量变换','峡谷飞行','纹理坐标']))
sections={'FIFO':dict(port='两格码头',edge='时钟与握手',run='五拍推演',wave='仿真记录',wrap='地址回绕',swap='同址读写',three='三格队列',vortex='Vortex 源码'),
'Grid':dict(isle='金砖',plan='俯视图',cross='过线时间',height='恢复高度',hit='命中记录',ties='边界情况',faces='露出的面',mask='缓冲区',timer='两种计时'),
'Sum':dict(eight='顺序累加',pairs='树形归约',bound='轮数下界',seven='非二次幂',warp='线程束',ptx='PTX',lanes='读回数据',use='无用结果',round='舍入误差')}
def stamp(n):return f'{int(n)//60}:{int(n)%60:02}'
def video(k):
 return f'<video controls playsinline preload="none" poster="{k}.jpg" src="{k}.mp4" id="{k}"></video>'
def links(k):
 return f'<a href="{k}.mp4">{labels[k]}　{stamp(qc[k]["sec"])}</a>'
html="""<!doctype html><html lang="zh"><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>第三轮 · 作品审阅</title>
<style>body{max-width:1240px;margin:auto;padding:3vw;background:#0d1623;color:#faf3df;font:17px/1.7 'Microsoft YaHei',sans-serif}h1{font-size:clamp(32px,5vw,72px);margin:0}h2{margin-top:65px}video,img{width:100%;display:block;margin:14px 0;border-radius:6px;background:#080d14;aspect-ratio:16/9}a{color:#99e5db;text-decoration:none;margin-right:16px}button,select{background:#213850;color:white;font:inherit;cursor:pointer;border:0;padding:6px 12px;margin:4px}button:hover{background:#305870}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,420px),1fr));gap:20px}details{margin:16px 0;color:#c8d5dc}summary{cursor:pointer}p{color:#c8d5dc}small{color:#c8914e}</style>
<a href="Studio.mp4">连续播放 · 26 章</a><br><small>ARCHITECTURE STUDIO　 /　 03</small><h1>队列、空间与并行计算</h1><p>研究作品　·　1080p　·　24 fps</p>"""
html+=''.join(f'<a href="#{k}">{labels[k]}</a>' for k in titles)+'<a href="#arts">艺术短片</a><a href="#ab">同步对照</a><a href="#lang">叙述对照</a><a href="qc.json">检测记录</a>'
for k in titles:
 cues=json.loads((out/(k+'.json')).read_text(encoding='utf8'))
 html+='<h2>'+links(k)+'</h2>'+video(k)
 body=''
 for key,i,s,t,l,n,h in cues:
  sec=round(t/24,3)
  def button(text):return f"""<button onclick="jump('{k}',{sec})">{stamp(sec)}　{escape(text)}</button>"""
  if not i and key in sections[k]:html+=button(sections[k][key])
  body+=button(s)
 html+=f'<details><summary>逐句定位　/　{len(cues)} 句</summary><a href="{k}.srt">字幕</a><p>{body}</p></details>'
def cards(names):return '<section>'+''.join('<div>'+video(k)+links(k)+'</div>' for k in names)+'</section>'
html+='<h2 id="arts">艺术短片</h2>'+cards(arts)
html+='<h2 id="ab">同一录音，切换画面</h2><p>先选一个版本看。第四拍更新前，丙在哪里？比较时以左窗为准，右窗静音。</p>'
for row in [list(films)[3:8],['flight','cut']]:
 html+='<article><section>'
 for j in range(2):
  opts=''.join(f'<option value="{k}" '+('selected' if i==j else '')+'>'+labels[k]+'</option>' for i,k in enumerate(row))
  html+=f'<div><select onchange="change(this)">{opts}</select>'+video(row[j])+'</div>'
 html+='</section><button onclick="sync(this)">同步播放 / 暂停</button><button onclick="sync(this,true)">从头比较</button><p>'+''.join(links(k) for k in row)+'</p></article>'
html+='<h2 id="lang">四种讲法</h2><p>首次观看只选一版。试着解释取走甲的同一拍，丙能否进入。再把容量改成三格。</p>'+cards(list(films)[8:12])
html+="""<script>
function jump(k,t){let v=document.getElementById(k);v.currentTime=t;v.play();v.scrollIntoView({block:'center'})}
function change(el){let v=el.nextElementSibling;v.src=el.value+'.mp4';v.poster=el.value+'.jpg'}
function sync(el,replay){let [a,b]=el.closest('article').querySelectorAll('video');b.muted=true;
if(!a.paused&&!replay){a.pause();b.pause();return}
if(replay||a.ended)a.currentTime=0;b.currentTime=a.currentTime;b.play();a.play();
a.ontimeupdate=()=>{if(!a.paused&&Math.abs(b.currentTime-a.currentTime)>.09)b.currentTime=a.currentTime};
a.onpause=()=>b.pause();a.onplay=()=>b.play();a.onseeked=()=>b.currentTime=a.currentTime}
</script></html>"""
for k in qc:
 assert (out/(k+'.jpg')).exists() and (out/(k+'.mp4')).exists() and k in html
(out/'index.html').write_text(html,encoding='utf8')
print([(k,qc[k]['sec']) for k in titles])
