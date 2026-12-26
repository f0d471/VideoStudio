import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {fileURLToPath} from 'node:url'
process.chdir(fileURLToPath(new URL('.',import.meta.url)))
const {X,Y,mac,sectors,med,runs}=await import('./points.mjs')
const {macView}=await import('./mac-view.mjs')
test('时钟标记、写入提示和显示值共用边沿，禁写时保留旧值',()=>{
 for(const [shot,s,old,value] of [['edge',1.46,0,8],['edge',3.35,8,23],['hold',1.645,23,23]]){
  const before=macView(shot,s-.001),after=macView(shot,s)
  assert.deepEqual([before.high,before.val,after.high,after.val],[false,old,true,value])
 }
 assert.equal(macView('hold',2).sum,104)
 assert.equal(macView('rtl',5).val,0)
 assert.throws(()=>macView('edge',NaN))
})
test('逆序跳转、重复取帧和换周期均可从同一条仿真记录恢复完整状态',()=>{
 const samples=[['rtl',0,0,false],['edge',1.46,0,true],['edge',1.92,1,false],
  ['edge',3.35,1,true],['hold',1,2,false],['hold',1.645,2,true]]
 for(const [shot,s,cycle,high] of [...samples,...samples.slice().reverse(),...samples]){
  const [a,b,en,old,p,sum,after]=mac[cycle]
  assert.deepEqual(macView(shot,s),{cycle,a,b,en,old,p,sum,after,high,val:high?after:old})
 }
})
test('六个 CUDA 顶点与两个有序变换逐列一致',()=>{
 for(let i=0;i<6;i++){
  let x=X[i],y=X[i+6]
  assert.deepEqual([Y[i],Y[i+6]],[2*x+3*y,y])
 }
 assert.equal(2*(X[0]+3*X[6]),38)
 assert.equal(Y[0]-Y[1],14)
})
test('整数电路的复位、写入与保持',()=>{
 assert.deepEqual(mac.map(r=>r.at(-1)),[8,23,23,8])
 assert.deepEqual(mac[2],[9,9,0,23,81,104,23])
})
test('每个输出编号在四项分块中恰好分配一次',()=>{
 for(const n of [128,256,512]){
  const seen=new Uint8Array(n*n)
  for(let by=0;by<n/16;by++)for(let bx=0;bx<n/32;bx++)
   for(let y=0;y<4;y++)for(let x=0;x<32;x++)for(let d=0;d<4;d++)
    seen[((by*4+y)*4+d)*n+bx*32+x]++
  assert.ok(seen.every(a=>a===1))
 }
 assert.deepEqual([sectors(4),sectors(4,4),sectors(2048)],[4,5,32])
})
test('三轮录制数据支持旁白中的方向和限定条件',()=>{
 for(const run of runs){
  assert.equal(run.length,81)
  for(const n of [128,256,512]){
   const rows=run.filter(a=>a[0]===n)
   assert.equal(new Set(rows.map(a=>a[5])).size,1)
   assert.ok(rows.every(a=>a[3]>0))
  }
  const r=med(512,'R4',run)/med(512,'B',run)
  assert.ok(r>.6&&r<.7)
 }
 assert.deepEqual(runs.map(run=>med(128,'R4',run)>med(128,'B',run)),[true,true,false])
 assert.equal(Math.round((med(128,'R4',runs[1])-med(128,'B',runs[1]))*1e5),12)
})
test('镜头编号唯一，段落均可配音',()=>{
 const lines=fs.readFileSync('script.txt','utf8').trim().split(/\r?\n/)
 const ids=new Set()
 for(const line of lines){
  const [id,body]=line.split('|')
  assert.ok(!ids.has(id)&&body.split('/').every(s=>s.length>0&&s.length<=44))
  ids.add(id)
 }
 assert.equal(ids.size,55)
})
