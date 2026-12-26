import test from 'node:test'
import assert from 'node:assert/strict'
import fs from 'node:fs'
import {runInNewContext} from 'node:vm'
const read=f=>fs.readFileSync(new URL('../courses/gpu/'+f,import.meta.url),'utf8')
const json=f=>JSON.parse(read(f+'.json'))
test('原始测量覆盖两个布局和三个规模，各轮首元素一致',()=>{
 const rows=read('research/gemm.csv').trim().split(/\r?\n/).slice(1).map(s=>s.split(','))
 assert.equal(rows.length,42)
 for(const n of [128,256,512]){
  const sample=rows.filter(r=>+r[0]===n)
  assert.equal(new Set(sample.map(r=>r[5])).size,1)
  for(const mode of ['B','BT'])for(let i=0;i<7;i++){
   const r=sample.filter(v=>v[1]===mode&&+v[2]===i)
   assert.equal(r.length,1)
   assert.ok(+r[0][3]>0)
   assert.equal(+r[0][4],n*n)
  }
 }
})
test('线性变换、地址区段与舍入反例',()=>{
 assert.deepEqual([5,6].map(y=>2*4+3*y),[23,26])
 for(const stride of [1,512]){
  const sectors=new Set(Array.from({length:32},(_,j)=>Math.floor(j*stride*4/32)))
  assert.equal(sectors.size,stride===1?4:32)
 }
 const product=(1+2**-23)*(1-2**-23)
 assert.equal(Math.fround(product)-1,0)
 assert.equal(Math.fround(product-1),-(2**-46))
})
test('审阅页脚本可逐项展开第一轮目标、切换片源和跳转',()=>{
 const data={goals:json('research/round1-knowledge'),needs:json('research/needs'),sources:json('research/findings'),decisions:json('research/reviews'),cards:[]}
 const element=()=>({children:[],value:'',paused:true,currentTime:0,append(x){this.children.push(x)},replaceChildren(){this.children=[]},insertAdjacentHTML(){},add(){},pause(){},classList:{toggle(){}}})
 const nodes=new Map()
 const document={createElement:element,querySelector(k){if(!nodes.has(k))nodes.set(k,element());return nodes.get(k)}}
 const js=read('research/room.html').split('<script>')[1].split('</script>')[0]
 runInNewContext(js.replace('/*DATA*/',()=>JSON.stringify(data)),{document,Option:class{}})
 const get=k=>nodes.get(k).children
 assert.equal(get('#graph').length,data.goals.length)
 for(const b of get('#graph'))b.onclick()
 get('#movies')[3].onclick()
 get('#jump')[1].onclick()
 assert.equal(nodes.get('video').currentTime,12)
 assert.equal(nodes.get('video').src,'access.mp4')
})
