// SPDX-License-Identifier: CC0-1.0
// OSM way 1260734155 © OpenStreetMap contributors, ODbL 1.0.
// Two switchbacks carry the blue canopy over the avenue. The landings
// are OSM turns. Deck and beam dimensions are estimates from paired
// Mapillary views in evidence/curbs/amelia.json.
export const ameliaCrossing=1260734155

// The two entry sidewalks are about 2 m apart in height. Interpolate the
// *absolute* deck heights through each run and keep both returns level.
export function fitCrossing(span,ground){
  const [id,layer,[points],piers,index]=span
  if(id!==ameliaCrossing)return span
  const s=[0]
  for(let i=1;i<points.length;i++){
    s.push(s[i-1]+Math.hypot(points[i][0]-points[i-1][0],points[i][1]-points[i-1][1]))
  }
  const closest=(x,z)=>{
    const dist=p=>Math.hypot(x-p[0],z-p[1])
    return points.reduce((best,p,i)=>dist(p)<dist(points[best])?i:best,0)
  }
  const [a,b,c,d,e,f]=[[1609.5,-7009.37],[1612.87,-7008.75],[1615.4,-7033.66],
    [1569.24,-7040.36],[1572.83,-7066.53],[1577.88,-7066.11]].map(p=>closest(...p))
  const last=s.length-1
  if(!(0<a&&a<b&&b<c&&c<d&&d<e&&e<f&&f<last))throw Error('Check Amelia crossing plan')
  const toe=i=>ground(...points[i].slice(0,2))+points[i][2]
  const low=toe(0),end=toe(last)
  const first=low+5.78,far=end+4.94
  const nearReturn=low+(first-low)*s[a]/(s[a]+s[c]-s[b])
  const farReturn=end+(far-end)*(s[last]-s[f])/(s[e]-s[d]+s[last]-s[f])
  const keys=[0,a,b,c,d,e,f,last],y=[low,nearReturn,nearReturn,first,far,farReturn,farReturn,end]
  const paths=points.map(([x,z],i)=>{
    const k=Math.max(1,keys.findIndex(n=>n>=i))
    const h=y[k-1]+(y[k]-y[k-1])*(s[i]-s[keys[k-1]])/(s[keys[k]]-s[keys[k-1]])
    return [x,z,h]
  })
  const supports=piers.map(([x,z,az],j)=>{
    const k=[a,c,d,e][j]
    if(k===undefined||Math.hypot(points[k][0]-x,points[k][1]-z)>4)
      throw Error('Check the Amelia landing supports')
    return [x,z,az,paths[k][2]-ground(x,z)]
  })
  return [id,layer,[paths],supports,index]
}

// A shallow blue roof with pale diagonal side frames, visibly different
// from the rounded roof on the Río Abajo crossing.
export function blueCanopy(batch,previous,row,i){
  const skin=(a,b,c,d)=>{batch.quad(a,b,c,d);batch.quad(d,c,b,a)}
  for(let j=0;j<2;j++){
    const a=j?0.5:-.07,b=j?1.07:.5
    const lo=j?2.63:2.34,hi=j?2.34:2.63
    batch.tint(j?0x2d6ebf:0x144c9b)
    skin(previous(a,lo),row(a,lo),row(b,hi),previous(b,hi))
  }
  for(const u of [0,1]){
    batch.tint(0x183b71)
    skin(previous(u,2.21),row(u,2.21),row(u,2.4),previous(u,2.4))
    batch.tint(0xd2d6d6)
    const h=i%2===0?2.24:1.02,k=3.26-h
    skin(previous(u,h-.09),row(u,k-.09),row(u,k+.08),previous(u,h+.08))
  }
}
