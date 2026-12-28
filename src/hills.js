import samaria from './samaria.json' with {type:'json'}

// Whole ways belong to their first tile, including paths across x=2000.
export const stairsByTile=new Map()
for(const way of samaria.ways) {
  const key=way.points[0].map(v=>Math.floor(v/2000)).join('_')
  if(!stairsByTile.has(key)) stairsByTile.set(key,[])
  stairsByTile.get(key).push(way)
}

// Width, rise and cadence are illustrative. The 50 m DSM cannot resolve
// individual flights. Share the edge at bends and end at footpath level.
export function stairProfile(points,height) {
  const edges=[]
  for(let i=1;i<points.length;i++) {
    const [x,z]=points[i-1],[u,v]=points[i],dx=u-x,dz=v-z
    const len=Math.hypot(dx,dz)
    const normal=[-.77*dz/len,.77*dx/len]
    if(i>1) {
      const edge=edges.at(-1)
      const k=1+Math.max(-.4,(normal[0]*edge.n[0]+normal[1]*edge.n[1])/.77**2)
      edge.n=edge.n.map((v,j)=>(v+normal[j])/k)
    } else edges.push({x,z,n:normal})
    const sections=Math.ceil(len/4)
    for(let j=1;j<=sections;j++) {
      const a=(j-1)/sections,b=j/sections
      const delta=height(x+dx*b,z+dz*b)-height(x+dx*a,z+dz*a)
      const steps=Math.max(1,Math.ceil(Math.abs(delta)/.16))
      for(let m=1;m<=steps;m++) {
        const f=(j-1+m/steps)/sections
        edges.push({x:x+dx*f,z:z+dz*f,n:normal})
      }
    }
  }
  for(const e of edges) {
    const [dx,dz]=e.n
    e.y=Math.max(height(e.x,e.z)+.35,height(e.x+dx,e.z+dz)+.17,height(e.x-dx,e.z-dz)+.17)
  }
  return edges
}

export function stairMesh(batch,ways,height) {
  const corner=({x,z,n},s,y)=>[x+s*n[0],y,z+s*n[1]]
  for(const way of ways) {
    const edges=stairProfile(way.points,height)
    for(let i=1;i<edges.length;i++) {
      const a=edges[i-1],b=edges[i]
      const top=(a.y+b.y)/2
      const l=corner(a,1,top),r=corner(a,-1,top),p=corner(b,1,top),q=corner(b,-1,top)
      batch.tint(i%2?0xc49e72:0xddbc8d)
      batch.quad(l,p,q,r)
      batch.tint(0x938a77)
      if(i>1 && Math.abs(a.prev-top)>.001)
        batch.quad(l,r,corner(a,-1,a.prev),corner(a,1,a.prev))
      b.prev=top
      for(const [s,u,v] of [[1,l,p],[-1,r,q]])
        batch.quad(u,v,corner(b,s,b.y-.9),corner(a,s,a.y-.9))
    }
  }
}
