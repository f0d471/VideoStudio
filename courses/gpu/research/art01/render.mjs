import {createCanvas} from '@napi-rs/canvas'
import fs from 'node:fs'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
const mode=process.argv[2]||'clay', proof=process.argv.includes('proof'), flat=mode==='plan', ink=mode==='print'
const W=1920,H=1080,F=24,L=22,canvas=createCanvas(W,H), c=canvas.getContext('2d')
const dir='../../../../out/gpu/research/round1/'
fs.mkdirSync(dir,{recursive:true})
const PI=Math.PI, mix=(x,y,t)=>x+(y-x)*t
let seed=1
const rand=()=>((seed=Math.imul(seed,1664525)+1013904223>>>0)/4294967296)
const paper=flat?'#f6f5ee':ink?'#ede4ca':'#efeae0', dark=ink?'#1f3032':'#192e3a', red=ink?'#ab3321':'#b13d20',blue='#14648a'
const bg=createCanvas(W,H),b=bg.getContext('2d')
let g=b.createLinearGradient(0,0,W,H)
g.addColorStop(0,paper);g.addColorStop(.52,flat?'#fffef7':'#fff9ed');g.addColorStop(1,flat?'#edf2ef':ink?'#dbceaf':'#d9d3c9')
b.fillStyle=g;b.fillRect(0,0,W,H)
for(let i=0;i<95000;i++){b.fillStyle=i%2?'#48321910':'#ffffff55';b.fillRect(rand()*W,rand()*H,ink?rand()*4:1,1)}
if(!ink&&!flat){
 const light=b.createLinearGradient(0,0,1920,1244)
 for(let i=0;i<=100;i++)light.addColorStop(i/100,'rgba(43,59,72,'+(.055*Math.max(0,Math.cos(i*.34)))+')')
 b.fillStyle=light;b.fillRect(0,0,W,H)
}
function path(p,fill,stroke,w=1,close=true){
 c.beginPath(); for(const [x,y] of p)c.lineTo(x,y)
 if(close)c.closePath()
 if(fill){c.fillStyle=fill;c.fill()}
 if(stroke){c.strokeStyle=stroke;c.lineWidth=w;c.stroke()}
}
function line(p,col,w=1){path(p,null,col,w,false)}
function dot(x,y,r,col){c.fillStyle=col;c.beginPath();c.arc(x,y,r,0,PI*2);c.fill()}
function text(s,x,y,n,color=dark,align='left',bold=true,font='Microsoft YaHei'){
 c.font=(bold?'bold ':'')+n+'px "'+font+'"'; c.textAlign=align;c.fillStyle=color;c.fillText(s,x,y)
}
function fade(a,draw){if(a<=0)return;c.save();c.globalAlpha*=a;draw();c.restore()}
function draw(t){
 seed=27
 const e=(a,d)=>{let v=Math.min(1,Math.max(0,(t-a)/d));return v*v*(3-2*v)}
 const rise=e(3,4), isolate=e(5.1,2.4),zoom=e(0,3),wide=e(10,2.4),m=e(15,2.5)
 const az=-.54*(1-rise), ca=Math.cos(az),sa=Math.sin(az),el=.53+rise*(PI/2-.53)
 const scale=mix(mix(92+zoom*10,85,rise),48,wide)
 const ox=mix(mix(894,766,rise),365,wide),oy=mix(mix(765,810,rise),687,wide)
 const project=([x,y,z=0],k=0)=>{
   x+=k*(x+3*y)
   return [ox+scale*(ca*x-sa*y),oy-scale*((sa*x+ca*y)*Math.sin(el)+z*Math.cos(el))]
 }
 const poly=(p,col,edge=flat?'#415563':ink?'#263432':null,w=flat?1.3:1.6,k=0)=>path(p.map(v=>project(v,k)),col,edge,w)
 const rect=(x,y,X,Y,z,col,edge,w,k)=>poly([[x,y,z],[X,y,z],[X,Y,z],[x,Y,z]],col,edge,w,k)
 const ramp=(p,q)=>{if(flat||ink)return p;let g=c.createLinearGradient(550,240,1160,830);g.addColorStop(0,p);g.addColorStop(1,q);return g}
 function box(x,y,X,Y,z,h,top,front,side){
  poly([[x,y,z],[X,y,z],[X,y,h],[x,y,h]],flat?'#dae5e5':front)
  poly([[X,y,z],[X,Y,z],[X,Y,h],[X,y,h]],flat?'#bed1d5':side)
  rect(x,y,X,Y,h,flat?'#fafaf4':top)
 }
 c.drawImage(bg,0,0)
 fade(1-e(3,2),()=>{
  if(ink){
   dot(1380,282,178,'#cb5335')
   for(let i=0;i<65;i++)line([[1190,308+i*2.5],[1580,308+i*2.5]],'#f5ebd2',.5+i/33)
  }else if(flat){
   for(let i=0;i<64;i++)for(let j=0;j<36;j++)dot(i*30,j*30,1.3,'#34557928')
  }
 })
 c.lineJoin='round';c.lineCap='round'
 fade(1-isolate,()=>{
  if(!flat){
   c.save();c.shadowColor='#35291b65';c.shadowBlur=34;c.shadowOffsetX=18;c.shadowOffsetY=28
   rect(-5,-2,6,7,-.42,'#9c9078',null);c.restore()
  }
  box(-5,-2,6,7,-.42,0,'#e5dac4','#c3b59d','#998976')
  for(let i=-4;i<=5;i++)line([project([i,-2]),project([i,7])],'#5448382b')
  for(let i=-1;i<=6;i++)line([project([-5,i]),project([6,i])],'#5448382b')
  rect(-4.9,-1.9,5.9,6.9,.01,flat?'#e5eeed':ramp('#407979','#93c3b2'))
  for(let i=0;i<270;i++){
   const x=rand()*10.2-4.8,y=rand()*8.6-1.8
   line([project([x,y]),project([x+.06+rand()*.4,y])],i%2?'#fffbe59a':'#263e4229',rand()*1.8+.4)
  }
  rect(-3.3,-.85,5.7,4.9,0,'#143d40aa',null)
  box(-3.55,-.6,4.6,5.7,0,.25,'#f4e9d1','#ded0b9','#b8a78b')
  for(let i=0;i<5;i++)box(-1.4,-1.98+i*.28,1.5,-1.70+i*.28,0,.05*(i+1),'#eee2c9','#c1ad90','#b8a98d')
  box(-2.62,.54,3.66,4.55,.25,2.05,'#374a49',ramp('#142f37','#496360'),'#203d3f')
  for(let i=0;i<14;i++){
   let x=-2.57+i*.47
   line([project([x,.53,.26]),project([x,.53,2])],flat?'#506b76':'#b0b9a7',2)
  }
  for(let i=0;i<20;i++){
   let y=.54+i*.20
   box(3.66,y,3.84,y+.055,.25,2.04,'#bf8447','#e4ac68','#835935')
  }
  for(const x of [-2.79,-1.75,1.76,3.43])box(x,.15,x+.11,.31,.25,2.08,'#f3dab0','#dfcba5','#97785a')
  for(let i=0;i<8;i++)box(-2.5+i*.2,.27,-2.43+i*.2,.43,.25,2.03,'#cda973','#e3b978','#794938')
  box(-3,0,4,5,1.96,2.12,'#dbcfac','#f8ebc8','#b09674')
 })
 // Four sloping planes share the ridge. P is the far right eave.
 function roof(k,ghost=false){
   const a=[-3,0,2.12],b=[4,0,2.12],d=[-3,5,2.12],h=[4,5,2.12],r=[-1,2.5,3.58],s=[2,2.5,3.58]
   const faces=[[a,d,r],[d,h,s,r],[h,b,s],[a,b,s,r]]
   const colors=flat?['#cadbe1','#f6f6ee','#bdd0d8','#e4ecec']:ink?['#d57641','#eea650','#84362b','#d24a2c']:['#c05934',ramp('#edbc81','#d47945'),'#934830',ramp('#efaa69','#b84d2d')]
   faces.forEach((face,i)=>poly(face,ghost?null:colors[i],ghost?dark:flat||ink?dark:'#82442f',ghost?2:ink?3:1.5,k))
   if(ghost)return
   for(let i=1;i<35;i++){
    let x=-3+i*.2, y=Math.min(1,(x+3)/2,(4-x)/2)
    line([[x,0,2.12],[x,2.5*y,2.12+1.46*y]].map(p=>project(p,k)),flat?'#506a7626':ink?'#80281999':'#76352290',1.3)
    if(!flat)line([[x+.02,0,2.12],[x+.02,2.5*y,2.12+1.46*y]].map(p=>project(p,k)),'#ffe2ab99',1)
   }
   line([project(r,k),project(s,k)],flat?blue:'#ffdaa0',4)
 }
 fade(1-isolate,()=>roof(0))
 fade(isolate,()=>{
   for(let i=-6;i<=30;i++)line([project([i,-2]),project([i,8])],i===0?dark:'#5d788a35',i===0?2:1)
   for(let j=-2;j<=8;j++)line([project([-6,j]),project([30,j])],j===0?dark:'#5d788a35',j===0?2:1)
   for(let i=0;i<=25;i+=5){let [x,y]=project([i,0]);if(x<1780)text(''+i,x,y+32,23,dark,'center',false)}
   text('y',ox-25,oy-7.6*scale,29)
   text('x',Math.min(1790,ox+29*scale),oy-15,29)
   fade(.45*m,()=>{c.setLineDash([8,7]);roof(0,true);c.setLineDash([])})
   fade(.78,()=>roof(m))
 })
 const [x,y]=project([4,5,2.12],m)
 fade(e(7.1,.75),()=>{
   c.setLineDash([8,7]);line([[ox,y],[x,y],[x,oy]],blue,3);c.setLineDash([])
   text('5',ox-18,y+9,30,blue,'right')
   fade(1-e(14.6,.4),()=>text('4',x+13,oy-14,30,blue,'left'))
   fade(e(17.5,.3),()=>text('23',x,oy-14,30,blue,'center'))
 })
 fade(e(.65,.8),()=>{
   dot(x,y,15,'#fffdf5');path([[x,y-10],[x-9,y+7],[x+9,y+7]],blue)
   line([[x+11,y-9],[x+49,y-47],[x+94,y-47]],dark,2)
   text('P',x+58,y-56,34)
 })

 fade(1-e(4.5,.75),()=>{
  text('屋檐上的点',95,133,65)
  text('从立体到平面',100,191,30,dark,'left',false)
 })
 fade(e(6.6,.6),()=>{
  text('顶点变换',92,110,49)
  text('P',95,205,42,blue)
  text('( 4, 5 )',140,205,42)
  fade(e(17.5,.5),()=>text('→  ( 23, 5 )',285,205,42,red))
 })
 fade(e(8.2,.7)*(1-e(10,.6)),()=>{
  text('横坐标  4',1360,530,42,blue)
  text('纵坐标  5',1360,604,42,blue)
 })
 fade(e(10.8,.7),()=>{
   text('新的横坐标',369,916,39,dark,'left',false)
   text('2 × 4',680,920,63,blue)
   fade(e(11.6,.6),()=>text('+',880,920,62))
   fade(e(12,.6),()=>text('3 × 5',969,920,63,red))
   fade(e(13,.7),()=>text('=  23',1205,920,63))
   fade(e(18,.8),()=>text('纵坐标保持为 5',960,1006,32,dark,'center',false))
 })
}
const codec=process.env.CODEC||'h264_nvenc'
const start=performance.now()
let drawTime=0
if(proof){
 for(const t of [2,5,8.6,14,19]){draw(t);fs.writeFileSync(dir+mode+t+'.png',canvas.toBuffer('image/png'))}
}else{
 const out=dir+mode+'.mp4'
 const child=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s',W+'x'+H,'-r',''+F,'-i','-', '-pix_fmt','yuv420p','-c:v',codec,...(codec==='libx264'?['-preset','veryfast','-crf','15']:['-preset','p5','-cq','16','-b:v','0']),'-movflags','+faststart',out],{windowsHide:true,stdio:['pipe','inherit','inherit']})
 const finished=once(child,'exit')
 for(let i=0;i<F*L;i++){
   let t=performance.now()
   draw(i/F)
   const data=canvas.data()
   drawTime+=performance.now()-t
   if(!child.stdin.write(data))await once(child.stdin,'drain')
 }
 child.stdin.end()
 if((await finished)[0]!==0)throw Error('ffmpeg')
 console.log(JSON.stringify({mode,codec,drawTime,elapsed:performance.now()-start,bytes:fs.statSync(out).size}))
}
