// Local stream profile through the mapped crossing. Extend the banks
// below the deck without lowering either abutment. Only the alignment
// comes from OSM. The channel and water heights are estimates.
export function channel({width,points,head=67.25,slope=.0045}) {
  let run=0
  const profile=points.map(([x,z],i)=>{
    if(i) run+=Math.hypot(x-points[i-1][0],z-points[i-1][1])
    return [x,head-run*slope,z]
  })
  return {width,points:profile,stream:true}
}
