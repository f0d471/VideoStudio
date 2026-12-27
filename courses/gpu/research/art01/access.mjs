import {createCanvas} from '@napi-rs/canvas'
import {spawn} from 'node:child_process'
import {once} from 'node:events'
import fs from 'node:fs'
const dir='../../../../out/gpu/research/round1/'
fs.mkdirSync(dir,{recursive:true})
const rows=fs.readFileSync('../gemm.csv','utf8').trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
const median=(n,b)=>rows.filter(r=>+r[0]===n&&r[1]===b).map(r=>+r[3]).sort((a,b)=>a-b)[3]
const W=1920,H=1080,C=createCanvas(W,H),c=C.getContext('2d')
const paper='#f6f2e7',ink='#1a3039',muted='#446069',blue='#11638a',rust='#a33e21'
function txt(s,x,y,size,color=ink,bold=true,align='left'){
 c.fillStyle=color;c.font=(bold?'bold ':'')+size+'px "Microsoft YaHei"';c.textAlign=align;c.fillText(s,x,y)
 if(x+(align==='left'?1:.5)*c.measureText(s).width>1900)throw Error(s)
}
function rect(x,y,w,h,color){c.fillStyle=color;c.fillRect(x,y,w,h)}

function frame(t){
 const e=(a,d)=>{let f=Math.min(1,Math.max(0,(t-a)/d));return f*f*(3-2*f)}
 rect(0,0,W,H,paper)
 const chart=t>=24, group=t>=12
 const phase=chart?3:group?2:1
 txt('矩阵乘法     /     访存',104,90,29,muted)
 for(let i=0;i<3;i++)rect(1620+i*67,68,53,7,i<phase?rust:'#d4d7ca')
 txt(chart?'相同的计算，耗时相差多少？':group?'同一步，看看相邻线程读哪里':'一个线程怎样读完一列？',100,192,67)
 const notice=t<4?'每个线程计算一个输出。它依次取出 B 的一列，与 A 的一行配对相乘。':
 t<8?'左边沿列向下读，右边先把列排成行。格子里的数字是存放位置的编号。':
 t<12?'只看一个线程，右边读到的元素紧挨着。':''
 if(!chart){
 const k=group?Math.min(6,Math.floor((t-12)/1.6)):Math.min(7,Math.floor(Math.max(0,t-1)/1.24))
 for(let side=0;side<2;side++){
 const origin=side?1100:213,base=344,S=63,col=side?rust:blue
 txt(side?'转置后按行存储':'原矩阵按行存储',origin,284,37,col)
 for(let y=0;y<8;y++)for(let x=0;x<8;x++){
 let lane=side?y:x,step=side?x:y
 const on=group?step===k:lane===1&&step===k
 const track=group?step===k:lane===1
 const X=origin+x*S,Y=base+y*S
 rect(X,Y,S-3,S-3,on?col:track?(side?'#f0cead':'#b9dbe2'):((x+y)%2?'#e8e6db':'#e4e2d7'))
 txt(String(8*y+x),X+30,Y+39,24,on?'#fff':track?ink:'#738081',track,'center')
 if(on && group){
 if(side)txt('T'+lane,origin-46,Y+39,21,col)
 else txt('T'+lane,X+29,base-9,21,col,true,'center')
 }
 }
 txt(group?(side?'相邻线程相隔 8 个元素':'相邻线程相隔 1 个元素'):(side?'下一项相隔 1 个元素':'下一项相隔 8 个元素'),origin,903,34,col)
 }
 txt(group?'第 '+(k+1)+' 步':'线程 T1',902,560,30,muted)
 txt('8 × 8',912,616,28,muted,false)
 txt(group?(t<17?'这里取 8 个线程示意。它们各算同一行里的一项，现在同时读到第 '+(k+1)+' 项。':'左边的地址连成一段。GPU 可以把邻近线程的读取合并到较少的访存事务中。'):notice,960,1011,35,ink,false,'center')
 }else{
 txt('RTX 4060 Laptop GPU    /    FP32    /    每次启动平均耗时的七轮中位数',103,270,31,muted,false)
 const a=median(512,'B'),b=median(512,'BT')
 for(let j=0;j<2;j++){
 const y=390+j*205,col=j?rust:blue,n=j?b:a,f=e(24.15+j*.4,1.1)
 txt(j?'转置存储':'原样存储',105,y+55,39,col)
 rect(362,y,1155*f*n/b,74,col)
 if(f===1)txt(n.toFixed(3)+' ms',397+1155*n/b,y+54,40,col)
 }
 txt('512 × 512',105,829,52)
 if(t>26)txt('原样存储用时约为转置存储的 1 / '+(b/a).toFixed(1),479,829,43)
 txt('输入已在显存中。两版均与 CPU 结果逐项一致，计时不含转置和数据传输。',104,996,35,ink,false)
 }
}
const ch=spawn('ffmpeg',['-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','24','-i','-','-pix_fmt','yuv420p','-c:v','h264_nvenc','-preset','p5','-cq','15','-b:v','0','-movflags','+faststart',dir+'access.mp4'],{windowsHide:true,stdio:['pipe','inherit','inherit']})
const done=once(ch,'exit')
let bytes,last=''
for(let i=0;i<32*24;i++){
 const t=i/24
 const key=t<24?Math.floor(t*12):t<26.1?i:9999
 if(key!==last){frame(t);bytes=Buffer.from(C.data());last=key}
 if(!ch.stdin.write(bytes))await once(ch.stdin,'drain')
}
ch.stdin.end()
if((await done)[0]!==0)throw Error('encode')
