import rows from '../models/lake.json' with {type:'json'}

// Static model stage shared with the adjoining lock sills. No ele nodes
// or operational levels are used. The source relief remains untouched.
export const lakeStage=16.82
const key=(x,z)=>x*100000+z
const weights=new Map(), shore=new Set()
for(const [z,...runs] of rows) {
  for(let i=0;i<runs.length;i+=3) {
    const [start,end,value]=runs.slice(i,i+3)
    for(let x=start;x<=end;x+=10) {
      weights.set(key(x,z),value/100)
      for(let a=Math.floor((x-1)/50);a<=Math.floor(x/50);a++)
        for(let b=Math.floor((z-1)/50);b<=Math.floor(z/50);b++) shore.add(key(a,b))
    }
  }
}
// Coarse triangles suffice in the constant interior.
for(const cell of shore) {
  let flat=true
  for(let i=0;i<=50&&flat;i+=10)for(let j=0;j<=50;j+=10)
    if(weights.get(cell*50+key(i,j))!==1){flat=false;break}
  if(flat)shore.delete(cell)
}
export function shoreline(x,z) {
  return shore.has(key(Math.floor(x/50),Math.floor(z/50)))
}

export function lakeGround(base) {
  function vertex(x,z) {
    const w=weights.get(key(x,z))??0
    return w===1?lakeStage:lakeStage*w+base(x,z)*(1-w)
  }
  return (x,z)=>{
    if(x< -10150||x> -8000||z< -5250||z> -2950)return base(x,z)
    const i=Math.floor(x/10)*10,j=Math.floor(z/10)*10
    if(x===i&&z===j)return vertex(x,z)
    // Use the same diagonal even along a finer neighbouring lock cell.
    const a=(x-i)/10,b=(z-j)/10,ne=vertex(i+10,j),sw=vertex(i,j+10)
    return a+b<1 ? vertex(i,j)*(1-a-b)+ne*a+sw*b :
      vertex(i+10,j+10)*(a+b-1)+ne*(1-b)+sw*(1-a)
  }
}
