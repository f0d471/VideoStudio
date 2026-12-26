import {mac} from './points.mjs'

// Position in spoken segments, not hardware time. Each row represents
// stable inputs immediately before one clock edge and the sampled result.
export function macView(shot,s) {
  if (!['rtl','edge','hold'].includes(shot) || !Number.isFinite(s) || s<0)
    throw Error('无效乘加镜头或旁白位置')
  const cycle=shot==='hold'?2:shot==='edge'&&s>=1.92?1:0
  const edge=shot==='rtl'?Infinity:[1.46,3.35,1.645][cycle]
  const [a,b,en,old,p,sum,after]=mac[cycle]
  const high=s>=edge
  return {cycle,a,b,en,old,p,sum,after,high,val:high?after:old}
}
