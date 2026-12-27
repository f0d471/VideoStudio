process.chdir(import.meta.dirname)
import {createRequire} from 'node:module'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import {roof,X,Y,med,mac,sectors,lab,runs} from './points.mjs'
import {macView} from './mac-view.mjs'
const {createCanvas}=createRequire(new URL('../art01/package.json',import.meta.url))('@napi-rs/canvas')
const out='../../../../out/gpu/research/round2/',tl=JSON.parse(fs.readFileSync(out+'timeline.json'))
const canvas=createCanvas(1920,1080),c=canvas.getContext('2d')
const ink='#1d373b',red='#b14624',blue='#116a91',teal='#207864',pale='#a09987',light='#ddd6c6',paper='#fcf7e9',gold='#d79839'
const lim=t=>Math.min(1,Math.max(0,t)),e=t=>lim(t)**2*(3-2*lim(t)),mix=(a,b,t)=>a+(b-a)*t
const bg=createCanvas(1920,1080),b=bg.getContext('2d')
let seed=27;const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
let gr=b.createLinearGradient(0,0,1920,950);for(let i=0;i<5;i++)gr.addColorStop(i/4,['#eae2d1','#fcf7e9','#fffaf0','#f6f2e8','#e9e2d2'][i])
b.fillStyle=gr;b.fillRect(0,0,1920,1080)
for(let i=0;i<80000;i++){b.fillStyle=i%2?'#a5804812':'#ffffff58';b.fillRect(1920*rand(),1080*rand(),2*rand(),1)}
function text(s,x,y,n=36,col=ink,align='left',font='Microsoft YaHei',weight='normal'){
 c.font=weight+' '+n+'px "'+font+'", "Microsoft YaHei"';c.textAlign=align;c.fillStyle=col;c.textBaseline='middle'
 let w=c.measureText(String(s)).width,l=x-(align=='center'?w/2:align=='right'?w:0)
 if(l<0||l+w>1920)throw Error([s,x,y,w])
 c.fillText(String(s),x,y)
}
const mid=(s,x,y,n=40,col=ink)=>text(s,x,y,n,col,'center')
const formula=(s,x,y,n=56,col=ink)=>text(s,x,y,n,col,'center','Georgia')
function poly(pts,fill,stroke,w=2,closed=true){
 c.beginPath();for(const [x,y] of pts)c.lineTo(x,y);if(closed)c.closePath()
 if(fill){c.fillStyle=fill;c.fill()}if(stroke){c.lineWidth=w;c.strokeStyle=stroke;c.stroke()}
}
const line=(a,b,col=ink,w=2)=>poly([a,b],null,col,w,false)
function box(x,y,w,h,col){c.fillStyle=col;c.fillRect(x,y,w,h)}
function dot([x,y],r,col){c.beginPath();c.arc(x,y,r,0,2*Math.PI);c.fillStyle=col;c.fill()}
function arrow(a,b,col=ink,w=5,t=1){
 if(t<=0)return
 let x=mix(a[0],b[0],t),y=mix(a[1],b[1],t),h=Math.atan2(y-a[1],x-a[0])
 line(a,[x,y],col,w);poly([[x,y],...[1,-1].map(i=>[x-19*Math.cos(h+i*.42),y-19*Math.sin(h+i*.42)])],col,col,2)
}
function fade(t,fn){if(t<=0)return;c.save();c.globalAlpha*=lim(t);fn();c.restore()}
function mat(a,x,y,dx=100,dy=98,colors=()=>ink){
 let w=a[0].length*dx/2,h=a.length*dy/2
 for(const i of [-1,1])poly([[x+i*(w-14),y-h],[x+i*w,y-h],[x+i*w,y+h],[x+i*(w-14),y+h]],null,ink,3,false)
 a.forEach((row,i)=>row.forEach((v,j)=>formula(v,x-w+(j+.5)*dx,y-h+(i+.5)*dy,Math.min(dx*.61,dy*.57),colors(i,j))))
}
function strip(vals,x,y,w,h,active=-1,col=blue,idx=false){
 vals.forEach((a,i)=>{
  let l=x+i*w,on=Array.isArray(active)?active.includes(i):active===i
  box(l,y,w-3,h,on?col:'#dcd9cb');box(l,y+h,w-3,6,on?ink:'#bfbba9')
  mid(a,l+w/2,y+h/2,Math.min(41,w*.52),on?paper:ink)
  if(idx)mid(i,l+w/2,y-30,26,pale)
 })
}
const names='point 坐标 vector 位移 units 单位向量 basis 基 scale 拉伸 shear 错切 sum 檐角的位置 linear 线性变换 proof 线性变换 derive 向量分解 matrix 矩阵 dot 点积 order 变换的顺序 compose 复合变换 multiply 矩阵乘法 shift 平移 ray 透视投影 depth 深度 batch 顶点矩阵 array 数组 code 顶点变换 trace 循环 gpu 并行计算 thread 线程 block 线程块 ptx 虚拟指令 fma 融合乘加 dep 数据依赖 rtl 整数乘加电路 edge 时钟上升沿 hold 写入使能 shape 加权求和 square 线性层 work 输出矩阵 warp 线程束 load 输入地址 sector 合并访问 transpose 转置 stride 地址间隔 compare 布局与用时 limits 测量范围 reuse 输入复用 four 寄存器分块 cost 并行度 bench 矩阵尺寸 judge 实现选择 return 屋顶放样'.split(' ')
const titles={repeat:'独立复测',large:'实现选择'};for(let i=0;i<names.length;i+=2)titles[names[i]]=names[i+1]
titles.judge='测量波动'
const keys=Object.keys(tl)
function draw(k,f){
 const {n,parts}=tl[k],u=f/n
 const id=parts.findIndex(p=>f<p[1]),seg=parts[id],t=(f-seg[0])/(seg[1]-seg[0]),s=id+t
 const go=(a,d=.54)=>e((s-a)/d)
 c.drawImage(bg,0,0);c.lineCap='round';c.lineJoin='round'
 const ch=[['point','空间与坐标'],['linear','线性变换'],['ray','空间与投影'],['batch','程序'],['thread','执行'],['rtl','电路'],['shape','矩阵计算'],['reuse','工程优化'],['return','水榭']].filter(([a])=>keys.indexOf(a)<=keys.indexOf(k))
 text(String(ch.length).padStart(2,'0'),112,92,58,red,'left','Georgia')
 line([208,64],[208,121],pale);text(titles[k],247,91,49,ink,'left','Microsoft YaHei','bold')
 text('水 榭     /     '+ch.at(-1)[1],1805,95,26,teal,'right');line([110,160],[1810,160],'#9a937e',1.4)
 if('point vector units basis scale shear sum linear proof derive matrix dot order shift return'.split(' ').includes(k)){
  const small=['point','vector','units','basis','scale','shift'].includes(k)
  const change=k=='shear'?go(0,.85):k=='scale'?0:k=='order'?1:small?0:1
  const zoom=k=='order'?go(0,1):0
  const scale=k=='scale'?1+go(.12,.95):k=='order'?1+go(.94,.55):small?1:2
  let skew=k=='shear'?3*go(.83,1.75):k=='order'?3*scale:k=='return'?3*go(.05,1.2):3*change
  const shift=k=='shift'?2*go(.99,.8):0
  const unit=mix(mix(['scale','shear'].includes(k)?60:84,37,change),26,zoom)
  const org=mix(494,374,change)
  const project=(x,y)=>[org+x*unit,740-y*unit]
  const xy=(x,y)=>project(scale*x+skew*y+shift,y)
  const P=xy(4,5),O=xy(0,0)
  c.save();c.beginPath();c.rect(100,194,1340,696);c.clip()
  for(let i=-5;i<43;i++)line(project(i,-4),project(i,25),i?light:ink,i?1:2)
  for(let i=-3;i<21;i++)line(project(-11,i),project(49,i),i?light:ink,i?1:2)
  function roofPlan(pts,alpha){
   const [a,b,d,h,r,v]=pts
   fade(alpha,()=>{for(let [i,q] of [[0,[b,a,v,r]],[1,[a,h,v]],[2,[h,d,r,v]],[3,[d,b,r]]])poly(q,['#f6bb7e','#c47849','#df8a53','#eeb27b'][i],'#813f2a',2)
    for(let j=1;j<35;j++){
     const at=(p,q,l)=>p.map((x,i)=>mix(x,q[i],l)),w=j/35
     line(at(d,h,w),at(r,v,w),'#f7e7c883',1.5);line(at(b,a,w),at(r,v,w),'#ffeed680',1)
    }
    for(let p of pts)dot(p,6,ink)})
  }
  if(scale!=1||skew||shift){c.setLineDash([8,8]);poly(roof.slice(0,4).map(p=>project(...p)),null,pale,3);c.setLineDash([])}
  let pts=roof.map(([x,y,a,b])=>k=='return'?project(mix(x,a,go(0,1.2)),mix(y,b,go(0,1.2))):xy(x,y))
  roofPlan(pts,['point','scale','shear','sum','return','order','shift'].includes(k)?.78:.16)
  if(k=='point'||k=='vector'||k=='units'||k=='basis'){
   const v=k=='point'?go(2,.48):1,w=k=='point'?go(2.46,.44):1
   for(let i=0;i<4;i++)arrow(project(i,0),project(i+1,0),blue,7,lim(v*4-i))
   for(let i=0;i<5;i++)arrow(project(4,i),project(4,i+1),teal,7,lim(w*5-i))
   if(k!='point')arrow(O,P,red,5,go(0))
   if(['units','basis'].includes(k)){arrow(O,project(0,1),teal,8);arrow(O,project(1,0),blue,8)}
   if(k=='basis'){arrow(O,project(-2,0),red,6,go(1));arrow(O,project(0,.5),red,6,go(1.43))}
  }else if(k!='return'){
   let h=k=='linear'||k=='proof'?1:4,l=k=='linear'||k=='proof'?1:5
   let end=xy(h,0)
   arrow(O,end,blue,7,k=='derive'?go(0):1)
   arrow(h===1?O:end,h===1?xy(0,l):P,teal,7,k=='derive'?go(1):1)
   if(h==1){arrow(O,P,red,3,go(1.9));dot(xy(0,1),6,teal)}
  }
  c.restore()
  dot(pts[0],14,paper);dot(pts[0],9,red)
  text('P',pts[0][0]+15,pts[0][1]-24,38,red,'left','Georgia')
  text('0',org-23,778,28)
  if(k=='return'&&s>=0){
   if(s<1.2)return
   pts.slice(0,4).forEach(([x,y],i)=>mid('('+roof[i].slice(2).join(', ')+')',x,y+(i<2?-58:56),29,ink))
   mid('GPU  /  6 个顶点',903,306,42,teal);return
  }
  let cx=small?1430:1606
  const phrases={
   point:['P','(4, 5)','x = 4     y = 5'],vector:['(4, 5)','(4, 0) + (0, 5)'],units:['(1, 0)     (0, 1)','4 (1, 0) + 5 (0, 1)'],basis:['(1, 0)     (0, 1)','(−2, 0)     (0, ½)','(x, y) = x (1, 0) + y (0, 1)'],
   scale:['x′ = 2x','2 × 4 = 8','P′ = (8, 5)'],shear:['y = 5','Δx = 3y','3 × 5 = 15'],sum:['8 + 15','(23, 5)'],linear:['(1, 0) → (2, 0)','(0, 1) → (3, 1)'],proof:['T(ku) = kT(u)','T(u + v)','= T(u) + T(v)'],derive:['4 (2, 0) = (8, 0)','5 (3, 1) = (15, 5)','(23, 5)'],order:['4 + 15 = 19','2 × 19 = 38','38 ≠ 23'],shift:['M 0 = 0','P′ = P + (2, 0)','P′ = (6, 5)']}
  if(k=='matrix'||k=='dot'){
   mat([[2,3],[0,1]],cx,394,98,94,(i,j)=>k=='matrix'?(j==1&&s<1?pale:j?teal:blue):i==(s>=2?1:0)?red:pale)
   fade(k=='dot'?1:go(3),()=>formula('2 × 4 + 3 × 5',cx,616,44,red))
   if(k=='dot')formula(s>=2?'0 × 4 + 1 × 5 = 5':'= 23',cx,725,39,teal)
  }else phrases[k].forEach((a,i)=>fade(go(i*.78,.32),()=>formula(a,cx,372+i*133,small?49:39,[blue,teal,red][i])))
  if(['linear','proof','derive','matrix','dot'].includes(k)){
   if(k=='proof'){formula('P = 4u + 5v',950,317,56);mid('T 表示变换，k 表示倍数',950,416,31)}
   const t1=['derive','matrix','dot'].includes(k)?1:go(.12,.82),t2=['derive','matrix','dot'].includes(k)?1:go(1,.76)
   const a=[338,413],v=[338+180*t2,353]
   arrow(a,[398+60*t1,413],blue,7);arrow(a,v,teal,7)
   formula('u',393+60*t1,453,37,blue);formula('v',v[0],319,37,teal)
   if(['matrix','dot'].includes(k))formula('P = (4, 5)',932,347,60,ink)
  }
  return
 }
 if(['compose','multiply'].includes(k)){
  const j=k=='compose'?Math.min(1,Math.floor(u*2)):Math.floor(u*4)%2,i=k=='compose'?-1:Math.floor(u*4/2)
  const color=(a,b)=>b==j?(a==i||i<0?red:ink):pale
  for(const [x,label] of [[386,'错切'],[927,'拉伸'],[1490,'合成']])mid(label,x,280,40,teal)
  mat([[1,3],[0,1]],386,503,134,127,(a,b)=>i<0||a==i?blue:pale);formula('×',660,503)
  mat([[2,0],[0,1]],927,503,134,127,color);formula('=',1208,503)
  mat([[2,3],[0,1]],1490,503,134,127,color)
  const eq=['1 × 2 + 3 × 0 = 2','1 × 0 + 3 × 1 = 3','0 × 2 + 1 × 0 = 0','0 × 0 + 1 × 1 = 1']
  formula(i<0?['(2, 0) → (2, 0)','(0, 1) → (3, 1)'][j]:eq[i*2+j],960,793,65,red)
  return
 }
 if(['ray','depth'].includes(k)){
  let D=k=='depth'?6+6*go(0,.87):6,pt=(x,y)=>[220+117*x,745-150*y]
  line(pt(-.5,0),pt(13,0));poly([pt(0,0),pt(D,3),pt(D,0)],'#dc986335',red,3)
  poly([pt(0,0),pt(2,6/D),pt(2,0)],'#14689430',blue,4)
  line(pt(2,0),pt(2,3.38),blue,2);line(pt(2,0),pt(2,6/D),blue,13)
  line(pt(D,0),pt(D,3),red,23);dot(pt(0,0),11,ink);mid('眼睛',211,799,30)
  mid('画面',454,230,34,blue);mid('2 m',346,788,32,blue);mid(+D.toFixed(1)+' m',pt(D,0)[0],800)
  mid('3 m',pt(D,0)[0]+79,432,38,red);mid((6/D).toFixed(1)+' m',362,pt(2,6/D)[1]-49,35,blue)
  fade(k=='depth'?go(.9):go(1),()=>formula('3 × 2 / '+Math.round(D)+' = '+(6/D).toFixed(1),D>9?856:1386,350,53))
  return
 }
 engineering(k,s,t,id,u,go)
}

const arg=process.argv.slice(2)
if(arg[0]==='mac-proof'){
 const {default:assert}=await import('node:assert/strict')
 const sample=(k,f)=>{
  draw(k,f)
  const crop=(x,y,w,h)=>Buffer.from(c.getImageData(x,y,w,h).data)
  return {value:crop(1290,450,172,90),clock:crop(460,750,350,125),label:crop(1000,345,175,90)}
 }
 for(const [k,part,position,write] of [['edge',1,.46,true],['edge',3,.35,true],['hold',1,.645,false]]){
  const [start,end]=tl[k].parts[part]
  const f=2*Math.ceil((start+(end-start)*position)/2)
  const before=sample(k,f-2),after=sample(k,f)
  for(const key of ['clock','value','label'])
   assert.equal(!before[key].equals(after[key]),key==='clock'||write,k+' @'+f+' '+key)
  console.log(k,f-2,f,write?'写入':'保持')
 }
 process.exit(0)
}
for(const k of arg.slice(1).length?arg.slice(1):Object.keys(titles)){
 const n=tl[k].n
 if(arg[0]=='proof'){
  for(const t of [.1,.48,.86]){
   draw(k,Math.floor(t*n))
   fs.writeFileSync(out+k+Math.round(t*10)+'.png',canvas.toBuffer('image/png'))
  }
 }else{
  const encoder=spawn('ffmpeg',['-v','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','24','-i','-','-c:v','h264_nvenc','-preset','p4','-cq','14','-pix_fmt','yuv420p',out+k+'.mp4'],{stdio:['pipe','ignore','inherit']})
  let last,buf
  for(let f=0;f<n;f++){
   const p=tl[k].parts.findIndex(a=>a[1]>f)
   const frame=['matrix','dot','point','vector','units','scale','shear','sum','linear','proof','derive','basis','shift','order','return','depth','ray'].includes(k)?f:Math.floor(f/2)*2
   if(frame!=last){draw(k,frame);buf=canvas.data();last=frame}
   if(!encoder.stdin.write(buf))await once(encoder.stdin,'drain')
  }
  encoder.stdin.end()
  if((await once(encoder,'exit'))[0])throw Error(k)
 }
 console.log(k)
}
function engineering(k,s,t,id,u,go){
 const j=Math.min(5,Math.floor(u*6))
 const row=(v,i)=>v.slice(i*6,i*6+6)
 const fixed=(str,x,y,col=ink,n=43)=>text(str,x,y,n,col,'left','Consolas')
 const grid=(x,y,w,h,n,m,fn)=>{
  for(let a=0;a<n;a++)for(let b=0;b<m;b++){
   const color=fn(a,b)
   box(x+b*w,y+a*h,w-3,h-3,color||'#d6d7ca')
  }
 }
 if(['batch','gpu','thread','block','dep'].includes(k)){
  const focus=k=='dep'?0:j
  if(k=='batch'){
   mid('变换',286,283);mid('六个顶点',940,283)
   mat([[2,3],[0,1]],286,472,90,95)
   formula('×',505,472);mat([row(X,0),row(X,1)],940,472,112,95,(i,a)=>a===j?red:i?teal:blue)
   formula('=',506,751)
   mat([row(Y,0),row(Y,1)],940,751,112,95,(i,a)=>a===j?red:ink)
   mid('x',1430,425,47,blue);mid('y',1430,525,47,teal)
   mid('变换后的坐标',1523,752,34)
   return
  }
  if(k=='dep'){
   mid('横坐标',216,323);mid('纵坐标',216,571)
   for(let a=0;a<2;a++){
    let y=323+a*248
    formula((a?'0':'2')+' × 4 + 0',512,y,47,a?teal:blue)
    arrow([660,y],[778,y],ink,3);dot([835,y],48,a?teal:blue);mid(a?0:8,835,y,43,paper)
    arrow([895,y],[1013,y],ink,3);formula((a?'1 × 5 + 0':'3 × 5 + 8'),1172,y,47)
    arrow([1322,y],[1449,y],ink,3);dot([1520,y],58,red);mid(a?5:23,1520,y,51,paper)
   }
   fade(go(2),()=>{mid('GPU 读回',277,804,31);strip(Y,424,765,102,76,[0,6],teal)})
   return
  }
  mid('顶点',214,277,33);mid('横坐标',214,554,33,blue);mid('纵坐标',214,747,33,teal)
  for(let a=0;a<6;a++){
   let x=446+a*223
   const on=k=='gpu'||a==focus
   fade(on?1:.56,()=>{
    formula('('+X[a]+', '+X[a+6]+')',x,280,45,ink)
    arrow([x,335],[x,422],on?red:pale,4,k=='gpu'?go(0,.91):1)
    for(let i=0;i<2;i++){
     let y=527+193*i
     dot([x,y],69,i?teal:blue)
     mid(k=='gpu'?Y[a+i*6]:'('+a+', '+i+')',x,y,40,paper)
     if(k!='gpu')mid('→  '+Y[a+6*i],x,y+100,34,red)
    }
   })
  }
  if(k=='block'){c.setLineDash([12,9]);poly([[321,421],[1680,421],[1680,881],[321,881]],null,red,3);c.setLineDash([]);mid('6 × 2',1761,650,35)}
  return
 }
 if(['code','array','trace'].includes(k)){
  const a=k=='trace'?Math.min(1,id):k=='array'?0:j
  mid('X',177,322,55);strip(X,244,281,120,87,id==0&&k=='array'?[]:[a,a+6],blue,true)
  if(k=='array'){
   for(let b of [0,1]){let x=304+720*b;arrow([x,525],[x,397],b?teal:blue);mid(b?'纵坐标':'横坐标',x+166,551,39,b?teal:blue)}
   formula('X[0] = 4                 X[6] = 5',944,749,62)
  }else{
   ;['for (let j=0; j<6; j++) {','  const x=X[j], y=X[j+6]','  Y[j]=2*x+3*y','  Y[j+6]=y','}'].forEach((q,i)=>fixed(q,242,455+i*62,i==id+1?red:ink))
   formula('j = '+a,1264,477,51,blue)
   formula('2 × '+(X[a]<0?'('+X[a]+')':X[a])+' + 3 × '+X[a+6]+' = '+Y[a],1264,591,51,red)
   if(k=='trace'&&id==2)formula('23 − 9 = 14',1264,695,46,teal)
   mid('Y',177,838,55);strip(Y.map((v,m)=>m%6<=a?v:''),244,797,120,87,[a,a+6],red)
  }
  return
 }
 if(['ptx','fma'].includes(k)){
  const q=k=='ptx'?0:Math.min(1,Math.floor(s/1.61))
  let a=mac[q]
  mid('PTX   /   sm_89',470,265,34,teal)
  ;['ld.global.f32 f1,[p0];','ld.global.f32 f2,[p1];','fma.rn.f32 f0,f1,f2,f0;'].forEach((z,i)=>fixed(z,152,411+119*i,i===(k=='ptx'?Math.min(1,id):2)?red:ink,42))
  for(let i=0;i<3;i++){
   const x=1025+i*269
   mid(['系数','坐标','累加值'][i],x,277,35)
   box(x-96,361,192,106,'#bf6b46');box(x-96,467,192,8,'#87472c')
   mid([a[0],a[1],a[3]][i],x,413,57,paper)
   fixed(['f1','f2','f0'][i],x-24,516,red)
   arrow([x,571],[1294+(i-1)*87,678],ink,3,go(.28))
  }
  formula(a[0]+' × '+a[1]+' + '+a[3]+' = '+a[6],1294,766,60,red)
  mid(k=='ptx'?'全局存储器 → 寄存器':'FP32   /   就近舍入，平局取偶',472,806,31,teal)
  return
 }
 if(['rtl','edge','hold'].includes(k)){
  const {a,b,en,old,p,sum,after,high,val}=macView(k,s)
  mid('8 位有符号输入',283,268,32)
  ;[a,b].forEach((v,i)=>{dot([225,376+i*151],50,blue);mid(v,225,376+i*151,47,paper);arrow([291,376+i*151],[434,437+i*38],ink,4)})
  dot([512,454],69,ink);mid('×',512,449,72,paper)
  arrow([589,454],[822,454],blue);formula(p,702,393,53,blue)
  dot([899,454],69,ink);mid('+',899,451,71,paper)
  arrow([978,454],[1210,454],en?blue:pale,5)
  if(!high||!en)formula(sum,1092,391,52,blue)
  box(1226,354,300,201,'#b6603b');mid('寄存器',1376,414,35,paper);mid(val,1376,494,62,paper)
  arrow([1540,453],[1746,453],teal);formula(val,1659,390,49,teal)
  poly([[1619,453],[1619,682],[899,682]],null,teal,5,false);arrow([899,682],[899,533],teal)
  mid('反馈',1197,637,31,teal)
  mid('写入  '+en,1373,238,36,en?teal:red);arrow([1373,279],[1373,337],en?teal:red,4)
  mid('时钟',219,819,35)
  poly([[338,853],[594,853],[594,779],[1149,779],[1149,853],[1600,853]],null,ink,4,false)
  dot([high?766:495,high?779:853],12,red)
  mid('上升沿',591,730,29,red); if(high&&en)mid('已写入',1090,391,33,teal)
  if(k!='rtl')mid(old+'   →   '+after,1734,813,34,red)
  return
 }
 if(['shape','square','work','warp'].includes(k)){
  if(k=='shape'){
   for(let i=0;i<2;i++){
    const n=i?12:2,y=i?608:292
    mid(i?'单个输出':'檐角横坐标',250,y+66,36)
    grid(488,y,69,64,2,n,(r,j)=>j<Math.ceil(u*18)?r?blue:teal:null)
    for(let j=0;j<n;j++)mid('×',521+j*69,y+62,28,paper)
    if(i){mid('…',1377,y+63,42);mid('512 项',870,y+197,32)}
    else mid('2 项',554,y+195,32)
    arrow([i?1425:700,y+64],[1537,y+64]);dot([1620,y+64],62,red);mid(i?'Σ':23,1620,y+64,48,paper)
   }
   return
  }
  if(k=='square'){mid('局部示意',1702,866,26,pale)
   for(let z=0;z<3;z++){
    const x=143+593*z
    mid(['权重   A','样本   B','输出   C'][z],x+210,280,41)
    let r=3,b=Math.floor(u*12)%12
    grid(x,374,35,35,12,12,(i,j)=>z===0?i===r?teal:null:z===1?j===b?blue:null:i===r&&j===b?red:null)
    if(z<2)mid(z?'=':'×',x+503,578,62)
    mid('512 × 512',x+210,857,33)
   }
   return
  }
  mid('线程块',228,342,37);mid('32 × 4',230,409,34,teal)
  grid(389,279,42,52,4,32,(i,b)=>k=='warp'?i===0?blue:null:i*32+b<128*go(0,1)?teal:null)
  for(const m of [0,1,2,3,15,31])mid(m,410+m*42,234,24)
  if(k=='work'){mid('一个线程块',932,528,28,teal)
   formula('512 × 512 = 262 144',956,649,70);formula('262 144 × 512 = 134 217 728',956,806,51,red)
  }else{
   arrow([1040,519],[1040,642]);mid('一个线程束',238,743,35)
   grid(389,708,42,75,1,32,(a,b)=>b<32*go(.1)?blue:null)
   for(const b of [0,1,2,3,15,31])mid(b,410+b*42,827,26)
  }
  return
 }
 if(['load','sector','transpose','stride'].includes(k)){
  const trans=k=='stride'||k=='transpose'&&s>1.47
  if(k=='transpose'){
   const z=go(1.33,.95)
   for(let i=0;i<8;i++)for(let j=0;j<8;j++){
    let x=253+73*mix(j,i,z),y=269+73*mix(i,j,z)
    box(x,y,68,68,j==0?blue:'#ded9cb')
    if(j===0)mid(i,x+34,y+34,32,paper)
   }
   mid('同一个线程',1309,325,42)
   formula(trans?'BT [ j, k ]':'B [ k, j ]',1309,520,67,teal)
   mid(trans?'每次前进 4 字节':'每次前进 2048 字节',1309,729,44,red)
   return
  }
  const step=trans?2048:4
  mid('线程编号',221,302,32)
  strip([0,1,2,3,4,5,6,7,'…',31],391,265,137,78,Math.floor(u*8),teal)
  for(let j=0;j<10;j++)if(j!==8){
   const x=460+j*137;arrow([x,369],[x,469],blue,3,go(0))
   mid((j==9?31:j)*step,x,520,32,blue)
  }
  mid('字节偏移',220,519,32)
  if(k=='load'){mid('权重 A',220,759,34);strip(Array(10).fill('A00'),391,717,137,81,[0,1,2,3,4,5,6,7,8,9],teal)}
  else{
   const count=sectors(step)
   for(let i=0;i<32;i++){
    const x=179+49*i
    if(trans||i%8==0)box(x-4,667,trans?44:386,97,trans?ink:i%16==0?teal:ink)
    box(x,677,trans?5:39,76,i<32*go(.58,1.2)?'#68b6c8':'#e1e0d4')
   }
   mid(count+' 个地址区间   ×   32 字节',960,851,41,red)
  }
  return
 }
 if(['reuse','four','cost'].includes(k)){
  const l=Math.floor(u*8)
  mid('权重',442,236,36);mid('输入',1011,236,36);mid('累加值',1564,236,36)
  for(let i=0;i<4;i++){
   const y=354+133*i
   grid(133,y-37,75,77,1,8,(a,b)=>b==l?teal:null)
   mid('×',826,y,51)
   if(k=='reuse')box(968,y-37,82,74,blue)
   else {line([1090,553],[1159,553],blue,5);line([1159,553],[1159,y],blue,5)}
   arrow([1159,y],[1388,y],blue,4,go(.08+i*.09))
   box(1418,y-43,307,86,'#b76643');mid('C [ '+i+',  j ]',1572,y,38,paper)
  }
  if(k!='reuse'){box(958,502,105,103,blue);mid('B',1011,553,47,paper)}
  mid(k=='cost'?'262 144 个线程   →   65 536 个线程':k=='four'?'1 个输入   ×   4 个权重':'同一列的四个结果',960,873,38,teal)
  return
 }
 if(k==='limits'){
  for(const [i,label] of ['转置与复制','启动计算','等待完成','读回核对'].entries()){
   const x=321+423*i
   mid(label,x,353,40,i===1||i===2?blue:ink)
   if(i<3)arrow([x+122,353],[x+298,353],ink,3)
   if(i===1)grid(x-151,428,19,60,1,16,(a,b)=>b<go(.01)*16?blue:null)
  }
  poly([[555,505],[555,535],[1361,535],[1361,505]],null,red,4,false)
  mid('计时区间    /    16 次',958,601,36,red)
  fade(go(1.13),()=>{mid('地址覆盖',337,773,38)
   mid('4 或 32 个区间',773,773,38,blue);mid('缓存命中次数',1283,773,38);mid('尚未测量',1610,773,38,red)})
  return
 }
 if(k==='judge'){
  mid('128 阶    /    九组实测',960,245,41)
  for(const [i,m] of ['B','R4'].entries()){
   const y=435+i*228
   mid(i?'每线程 4 项':'每线程 1 项',254,y,32)
   line([441,y],[1681,y],pale,2)
   lab.filter(a=>a[0]===128&&a[1]===m).forEach((a,j)=>fade(go(j*.085,.3),()=>dot([441+13777*a[3],y+(j-4)*11],8,i?red:blue)))
   const x=441+13777*med(128,m)
   line([x,y-68],[x,y+68],ink,3);mid('中位数   '+med(128,m)+' ms',x+67,y-101,28)
  }
  for(let j=0;j<=3;j++)mid((j*.03).toFixed(2)+' ms',441+j*413,783,28)
  mid('每个圆点是一组计时结果',958,882,32,teal)
  return
 }
 if(k==='repeat'||k==='large'){
  const n=k==='repeat'?128:512
  mid(n+' 阶    /    每组平均用时的中位数',954,245,41)
  for(const [i,r] of runs.entries()){
   let y=388+i*178
   mid('第 '+(i+1)+' 轮',218,y+21,33)
   for(let j=0;j<2;j++){
    let v=med(n,j?'R4':'B',r)*1000,w=v*(n===128?48:2.75)
    mid(j?'每线程 4 项':'每线程 1 项',460,y+j*60,30)
    box(631,y+j*60-19,w*go(.36*i,.52),38,j?red:blue)
    fade(go(.36*i+.18),()=>text(v.toFixed(3)+' μs',663+w,y+j*60,33,j?red:blue))
   }
  }
  mid('1 微秒 = 0.001 毫秒',956,903,29,teal)
  return
 }
 if(['compare','bench'].includes(k)){
  const base=k==='compare',metric=base?'BT':'R4';if(!base)mid('各尺寸单独定标',1620,241,26,pale)
  mid('RTX 4060 Laptop GPU     /     FP32',962,245,34)
  const ns=base?[512]:[512,128]
  ns.forEach((n,i)=>{
   let y=(base?445:371)+i*269
   mid(n+' 阶',208,y+46,39)
   const max=Math.max(med(n,'B'),med(n,metric))
   for(let j=0;j<2;j++){
    let m=j?metric:'B',v=med(n,m),w=871*v/max
    mid(base?j?'预先转置':'原布局':j?'每线程 4 项':'每线程 1 项',475,y+j*94,34)
    box(640,y+j*94-29,w*go(.04+i*.87+j*.27,.49),58,j?red:blue)
    fade(go(.22+i*.87+j*.27),()=>text(v.toFixed(n==128?5:4)+' ms',670+w,y+j*94,35,j?red:blue))
   }
  })
  mid('9 组中位数    ·    每组 16 次    ·    不计转置和传输',958,885,32,teal)
  return
 }
 throw Error(k)
}
