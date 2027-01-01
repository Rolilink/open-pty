// Anchor each crossing to its structural model's cell. Keep its ways
// together so shared ends are mitered and lane markings keep their phase.
const canalDeckAnchors=new Map([
  ...[863696429,147612377,1294803418,1294803421].map(id=>[id,{origin:[-4939.12,2960.62],site:'americasarco'}]),
  ...[147612784,147612785].map(id=>[id,{origin:[-12632,-6788],site:'centenariotorres'}])
])

export function canalStructure(id) {
  return canalDeckAnchors.get(id)?.site
}

export function canalDeckOwner(way,size) {
  const anchor=way.deckRef && canalDeckAnchors.get(way.id)
  if(anchor)return anchor.origin.map(value=>Math.floor(value/size))
}

// Keep whole canal decks in the owner cell. Clip other roads to their
// block, including interpolated height at the cut edge.
export function blockRoads(ways,x,z,size) {
  const out=[]
  const bounds=[[0,x*size,(x+1)*size],[2,z*size,(z+1)*size]]
  for(const way of ways) {
    const owner=canalDeckOwner(way,size)
    if(owner) {
      if(owner[0]===x && owner[1]===z)out.push(way)
      continue
    }
    let run,chainage=0,start,end,length,keepsStart
    function finish(keepsEnd=false) {
      if(!run)return
      // The mesher measures horizontal distance starting at each run's first point.
      const local=s=>Math.min(length,Math.max(0,s-start))
      // Adjacent runs must not both build a support on the cut. Give
      // it to the outgoing run and retain the original way's last pier.
      const inside=s=>s>=start&&(s<end||(keepsEnd&&s===end))
      if(Array.isArray(way.openEdges))run.openEdges=way.openEdges
        .filter(([,a,b])=>a<end&&b>start)
        .map(([side,a,b])=>[side,local(a),local(b)])
      if(Array.isArray(way.piers))run.piers=way.piers.filter(inside).map(local)
      if(Array.isArray(way.singlePiers))run.singlePiers=way.singlePiers
        .filter(([s])=>inside(s)).map(([s,offset])=>[local(s),offset])
      if(!(way.deckAtStart===true ? keepsStart : keepsEnd))delete run.deckAxis
      out.push(run)
      run=null
    }
    for(let i=1;i<way.points.length;i++) {
      const a=way.points[i-1], b=way.points[i]
      const segmentStart=chainage,distance=Math.hypot(b[0]-a[0],b[2]-a[2])
      chainage+=distance
      let lo=0,hi=1
      for(const [k,min,max] of bounds) {
        const d=b[k]-a[k]
        if(d===0) {
          // A road along an edge belongs to the positive side only.
          if(a[k]<min||a[k]>=max)hi=0
        } else {
          const u=(min-a[k])/d,v=(max-a[k])/d
          lo=Math.max(lo,Math.min(u,v))
          hi=Math.min(hi,Math.max(u,v))
        }
      }
      if(lo>=hi) {
        finish()
        continue
      }
      const at=t=>t===0?a:t===1?b:a.map((v,j)=>v+(b[j]-v)*t)
      const groundAt=t=>{
        const u=way.groundY[i-1],v=way.groundY[i]
        return t===0?u:t===1?v:u+(v-u)*t
      }
      if(!run||lo>0) {
        finish()
        run={...way,points:[at(lo)]}
        if(Array.isArray(way.groundY))run.groundY=[groundAt(lo)]
        keepsStart=i===1&&lo===0
        start=segmentStart+distance*lo
        length=0
      }
      const last=run.points.at(-1),next=at(hi)
      length+=Math.hypot(next[0]-last[0],next[2]-last[2])
      run.points.push(next)
      if(Array.isArray(way.groundY))run.groundY.push(groundAt(hi))
      end=segmentStart+distance*hi
      if(hi<1)finish()
    }
    finish(true)
  }
  return out
}
