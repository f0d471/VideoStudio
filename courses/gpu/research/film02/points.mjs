import fs from 'node:fs'
import assert from 'node:assert/strict'
const csv=name=>fs.readFileSync(new URL(name+'.csv',import.meta.url),'utf8').trim().split(/\r?\n/).slice(1).map(r=>r.split(',').map(v=>isNaN(+v)?v:+v))
export const roof=csv('roof'), mac=csv('mac'),lab=csv('lab')
export const X=roof.map(p=>p[0]).concat(roof.map(p=>p[1]))
export const Y=[]
for(let j=0;j<6;j++){
  const x=X[j], y=X[j+6]
  Y[j]=2*x+3*y
  Y[j+6]=y
}
assert.equal(roof.length,6)
roof.forEach(([x,y,u,v],i)=>assert.deepEqual([Y[i],Y[i+6]],[u,v]))
let acc=0
for(const [a,b,en,q,p,s,r] of mac){
 assert.deepEqual([q,p,s,r],[acc,a*b,acc+a*b,en?acc+a*b:acc]);acc=r
}
export const runs=[lab,csv('retest'),csv('verify')]
export function med(n,m,run=lab){
 let times=run.filter(a=>a[0]==n&&a[1]==m)
 assert.equal(new Set(times.map(a=>a[2])).size,9)
 assert.ok(times.every(a=>a[4]==n*n))
 return times.map(a=>a[3]).sort((a,b)=>a-b)[4]
}
for(const run of runs)for(const n of [128,256,512]) for(const m of ['B','BT','R4'])med(n,m,run)
export function sectors(stride,offset=0){return new Set(Array.from({length:32},(_,i)=>Math.floor((offset+i*stride)/32))).size}
assert.deepEqual([sectors(4),sectors(2048),sectors(4,4)],[4,32,5])
