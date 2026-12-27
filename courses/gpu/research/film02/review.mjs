process.chdir(import.meta.dirname)
import fs from 'node:fs'
import {lab,med} from './points.mjs'
const root='../../../../out/gpu/research/round2/'
const timeline=JSON.parse(fs.readFileSync(root+'timeline.json'))
const qc=JSON.parse(fs.readFileSync(root+'qc.json'))
const chapters=[
 ['home','水榭','拉宽一座建筑，柱子和梁如何保持连接？'],
 ['point','坐标与几何','把后檐换到 y = 3，错切后它向右移几格？'],
 ['linear','矩阵与线性变换','同样的两步操作，为什么交换顺序后得到 38？'],
 ['camera','透视投影','柱子的高度保持不变，距离加倍，影像多高？'],
 ['batch','程序与数组','把顶点改成八个，为什么纵坐标的起始下标要改？'],
 ['thread','GPU 线程与乘加','十二个线程里，哪个负责计算第二个点的纵坐标？'],
 ['rtl','寄存器与时钟','加法器输出 104，为什么读回的还是 23？'],
 ['shape','矩阵乘法与访存','一组线程同时取数和一个线程连续取数，差别在哪里？'],
 ['reuse','复用与并行度','为什么不能只测试一个尺寸？'],
 ['return','回到水榭','两个构件共用一个端点。变形以后还会重合吗？']
]
const time=f=>[Math.floor(f/1440),Math.floor(f/24)%60].map(i=>String(i).padStart(2,'0')).join(':')
const html=`<!doctype html><html lang=zh><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1">
<title>水榭 · 第二轮研究</title><style>
body{margin:4vw auto;max-width:1500px;background:#f7f3e9;color:#1d373b;font:17px/1.7 "Microsoft YaHei";padding:0 4vw}
h1{font:normal clamp(30px,3vw,52px) SimSun,serif;margin:8px 0 36px}
small,a{color:#a84323}a{margin-right:22px}main{display:grid;grid-template-columns:3fr 1fr;gap:2vw}video{width:100%;background:#233}button{cursor:pointer;font:inherit;display:block;text-align:left;color:inherit;border:0;border-bottom:1px solid #cfc6ae;background:none;padding:.54em 0;width:100%}button:hover,button.sel{color:#ae4421}b{font:17px Georgia;margin-right:19px}p{margin:1em 0}table{border-collapse:collapse;width:100%}td,th{text-align:left;border-bottom:1px solid #cfc6ae;padding:10px}section{margin:55px 0}img{width:100%}@media(max-width:900px){main{display:block}body{font-size:15px}}
</style><small>VideoStudio　 /　 02</small><h1>水榭　 一座建筑，如何成为一次计算？</h1>
<main><div><video controls preload=metadata poster=wide-film.jpg src=WaterPavilion-709.mp4></video><p id=prompt></p><a href=WaterPavilion-709.mp4>打开成片</a><a href=film.srt>字幕</a><a href="../../../../courses/gpu/research/film02/script.txt">完整旁白</a><a href="qc.json">导出检查</a></div><nav>${chapters.map(([key,title,q])=>'<button data-t="'+timeline[key].start/24+'" data-q="'+q+'"><b>'+time(timeline[key].start)+'</b>'+title+'</button>').join('')}</nav></main>
<section><h2>实测　 /　 每次计算用时</h2><p>RTX 4060 Laptop GPU　·　单精度　·　单位为毫秒　·　每种配置取九组中位数</p><table><tr><th>方阵</th><th>原布局</th><th>预转置</th><th>每线程四项</th></tr>${[128,256,512].map(n=>'<tr><td>'+n+'</td>'+['B','BT','R4'].map(m=>'<td>'+med(n,m).toFixed(6)+'</td>').join('')+'</tr>').join('')}</table><p>每组连续启动 16 次并同步，预转置与传输在计时之外。单独的屋顶实验只核对结果。</p>
<a href="../../../../courses/gpu/research/film02/lab.csv">首轮 ${lab.length} 组</a><a href="../../../../courses/gpu/research/film02/retest.csv">第二轮</a><a href="../../../../courses/gpu/research/film02/verify.csv">第三轮</a><a href="../../../../courses/gpu/research/film02/roof.csv">六个顶点</a><a href="../../../../courses/gpu/research/film02/mac.csv">电路仿真</a><p>复测中，128 阶两种实现的快慢顺序出现反转。512 阶每线程四项的版本三轮都更快。</p><img loading=lazy src=repeat-film.jpg alt="128 阶的三次独立测量"></section>
<section><h2>专项对照</h2><p>同机位三种着色强度，从连续明暗到分层明暗。片中采用中间附近的参数。</p><video controls preload=none src=styles.mp4 poster=variants.jpg></video><p><a href=dry.mp4>开场 · 旁白</a><a href=mix.mp4>开场 · 旁白与环境声</a></p></section>
<img src=film.jpg><p>${qc.frames} 帧　 /　 ${qc.shots} 段　 /　 ${qc.subtitles} 句</p>
<script>const v=document.querySelector('video'),buttons=[...document.querySelectorAll('button')];for(const b of buttons)b.onclick=()=>{v.currentTime=+b.dataset.t;v.play()};function sync(){let active=buttons.filter(b=>+b.dataset.t<=v.currentTime).pop();for(const b of buttons)b.classList.toggle('sel',b===active);document.querySelector('#prompt').textContent=active.dataset.q}v.ontimeupdate=sync;sync()</script></html>`
for(const m of html.matchAll(/(?:src|href|poster)=["']?([^\s>"']+)/g))if(!fs.existsSync(root+m[1]))throw Error(m[1])
fs.writeFileSync(root+'index.html',html)
