import fs from 'node:fs'
import {execFileSync} from 'node:child_process'
import {dirname,resolve} from 'node:path'
import {fileURLToPath} from 'node:url'
const base=dirname(fileURLToPath(import.meta.url))
const output=resolve(base,'../../../out/gpu/research/round1')
fs.mkdirSync(output,{recursive:true})
const read=f=>JSON.parse(fs.readFileSync(resolve(base,f+'.json'),'utf8'))
const goals=read('round1-knowledge'), needs=read('needs'),sources=read('findings'),decisions=read('reviews')
const cards=['CUDA · 图 3｜对齐的相邻读取','CUDA · 图 6｜跨步读取','CUDA · 图 11｜块与矩阵','Caltech CS179｜合并访问','GA100 · 图 6｜全芯片与产品','RDNA4 · 图 2｜共享层次','FlashAttention · 图 1｜分块','FlashAttention · 图 2｜运行对照','Roofline · 图 3｜算力与带宽']
const movies=['print','clay','plan','access']
for(const [i,key] of movies.entries()){
 const f=resolve(output,key+'.mp4')
 const v=JSON.parse(execFileSync('ffprobe',['-v','error','-select_streams','v:0','-show_streams','-of','json',f])).streams[0]
 if(v.width!==1920||v.height!==1080||v.r_frame_rate!=='24/1'||Number(v.nb_frames)!==(i===3?768:528))throw Error(key)
 execFileSync('ffmpeg',['-v','error','-y','-ss',i===3?'15':'2','-i',f,'-frames:v','1','-q:v','2',resolve(output,key+'-hero.jpg')])
}
for(let j=1;j<=9;j++)fs.accessSync(resolve(output,'refs/'+j+'.jpg'))
const data=JSON.stringify({goals,needs,sources,decisions,cards}).replaceAll('<','\\u003c')
fs.writeFileSync(resolve(output,'index.html'),fs.readFileSync(resolve(base,'room.html'),'utf8').replace('/*DATA*/',()=>data))
