// OSM surface ways cross the roof of the two Sur tunnels. Keep the
// boulevard on the upper level while the carriageways use the cut below.
const surface=new Set([82306572,49863694,372145818,557494942,1255797902,
  1255797903,1255797904,1255797905,1256322636,1256322639,380786876,1247022977])
// Taper into the existing Balboa decks along the mapped continuations.
const upper=new Map([[74465912,[405,-782]],[557461660,[420,-795]],
  [1260648287,[420,-825]],[1260660957,[405,-782]],[1260660958,[420,-795]],[1268505409,[386,-833]]])
export function streetLevel(id,base) {
  if(upper.has(id)) {
    const [u,v]=upper.get(id)
    return (x,z)=>{
      const t=Math.min(1,Math.max(0,(Math.hypot(x-u,z-v)-8)/88))
      return 12.9+(base(x,z)-12.9)*t
    }
  }
  // Short streets tagged bridge over the stream continue at the lower
  // boulevard level. Other crossings retain their independent upper deck.
  if(id===41311771 || id===788601013) return (x,z)=>base(x,z)-3.515
  if(id===179183837 || id===82212396 || id===1592547421)
    return (x,z)=>base(x,z)+2.5
  if(!surface.has(id)) return base
  return (x,z)=>{
    const y=base(x,z)
    const edge=Math.max(405-x,x-540,Math.abs(z+1174)-25,0)
    return y+Math.max(0,13.14-y)*Math.max(0,1-edge/36)
  }
}

// Internal cross section shared by topsoil and retaining walls. Profiles
// sampled at the two ends include the small skew between the bores.
export function cover(T,ways,ground) {
  const tube=ways.find(w=>w.id===26488072)
  const reverse=ways.find(w=>w.id===386415590)
  const pos=[],rgb=[]
  const quad=(a,b,c,d,hex)=>{
    const color=new T.Color(hex)
    for(const p of [a,b,c,c,d,a]) {
      pos.push(...p)
      rgb.push(color.r,color.g,color.b)
    }
  }
  const rows=tube.points.map(([x,y,z],i,points)=>{
    const a=points[Math.max(0,i-1)],b=points[Math.min(i+1,points.length-1)]
    const yaw=Math.atan2(b[2]-a[2],b[0]-a[0])
    const nx=-Math.sin(yaw),nz=Math.cos(yaw)
    const left=i===0?reverse.points.at(-1):i===points.length-1?reverse.points[0]:[x-9.5*nx,y,z-9.5*nz]
    const point=(side,w,h)=>{
      const X=(side<0?left[0]:x)+w*side*nx,Z=(side<0?left[2]:z)+w*side*nz
      return [X,h??ground(X,Z)-.15,Z]
    }
    return [-1,1].map(s=>[point(s,5,5.52),point(s,5,13.05),point(s,14,13.05),point(s,27)])
  })
  for(let i=1;i<rows.length;i++) {
    const [a,b]=rows[i-1],[c,d]=rows[i]
    quad(a[1],b[1],d[1],c[1],0xa1af83)
    for(const [u,v] of [[a,c],[b,d]]) {
      quad(u[0],v[0],v[1],u[1],0x939188)
      quad(u[1],v[1],v[2],u[2],0xa1af83)
      quad(u[2],v[2],v[3],u[3],0x89996f)
    }
  }
  for(const [a,b] of [rows[0],rows.at(-1)]) {
    const low=([x,,z],y)=>[x,y,z]
    quad(low(a[1],12.77),a[1],b[1],low(b[1],12.77),0xa6a598)
    for(const side of [a,b]) for(const i of [1,2]) {
      const p=side[i],q=side[i+1]
      quad(low(p,5.5),p,q,low(q,5.5),0x99998f)
    }
  }
  const geometry=new T.BufferGeometry()
  geometry.setAttribute('position',new T.Float32BufferAttribute(pos,3))
  geometry.setAttribute('color',new T.Float32BufferAttribute(rgb,3))
  geometry.computeVertexNormals()
  const mesh=new T.Mesh(geometry,new T.MeshLambertMaterial({side:T.DoubleSide,vertexColors:true}))
  mesh.receiveShadow=true
  return mesh
}

// Detailed street sections only around the two new sites, tunnel cover
// and interchange. Widths and markings are illustrative, not lane advice.
// Transístmica northbound tapers to two tagged lanes at Los Andes.
const twoLane=new Set([1317721362,1317721363,1427235712,778634929])
const threeLane=new Set([1317721364,1317721365,1264159361,29425218])
export function carriagewayWidth(id,width) {
  return twoLane.has(id)?8:threeLane.has(id)?9.6:width
}
const streets=new Set([...twoLane,...threeLane,858710467,1238068612,1257919935,622468068,
  1242057342,81947016,179974185,559475654,620373457,81815705,563407934,
  152176395,619873990,41311771,788601013,619857261,788601014,
  559521694,619857254,619857262,619857276,153759587,153759595,152179557,176421634,
  661585263,673890174,673890175,673890176,673890177,82306585,82306593,1257548739,
  82306605,619201450,619201451,1256641183,82306577,82306588,49155782])
export function blockStreet(batch,id,points,width,y,ground) {
  if(!streets.has(id)&&!surface.has(id)) return false
  width=carriagewayWidth(id,width)
  // Neutral curb, paving along the frontage, contrasting asphalt.
  batch.tint(0xc6c2b4)
  batch.street(points,width+(width>=9?2.8:1.6),y-.08,ground,.07,true)
  batch.tint(0x858787)
  batch.street(points,width,y,ground,.09,true)
  if(width>=9||twoLane.has(id)) {
    batch.tint(0xf6edcf)
    let start=0
    for(let i=1;i<points.length;i++) {
      const [x,z]=points[i-1],[a,b]=points[i],dx=a-x,dz=b-z,L=Math.hypot(dx,dz)
      const p=(d,s)=>[x+(d*dx-s*dz)/L,z+(d*dz+s*dx)/L]
      for(const side of [-1,1]) {
        const offset=side*(width/2-.35)
        batch.street([p(0,offset),p(L,offset)],.12,y+.045,ground,0,true)
      }
      const lanes=width>=9.6?3:2
      for(let j=1;j<lanes;j++) {
        const s=(j/lanes-.5)*width
        for(let k=-(start%10);k<L;k+=10) {
          const lo=Math.max(0,k),hi=Math.min(L,k+3.1)
          if(hi-lo>.05) batch.street([p(lo,s),p(hi,s)],.14,y+.055,ground,0,true)
        }
      }
      start+=L
    }
  }
  return true
}

// Treat the adjoining low blocks as one streetscape. Give the existing
// footprints a recessed colour band, shop bays and a light roof edge.
// Nothing projects onto the sidewalk. All faces retain their source ID.
const frontage=new Set(['w533186429','w533186435','w533186446','w728888781','w728888782','w853860001','w1282243940',
  'w1282243941','w1282243946','w1591183707','w146640746','w366748213'])
export function shopfronts(blocks,id,rings,base,top) {
  if(!frontage.has(id)) return
  const ring=rings[0]
  const area=ring.reduce((sum,[x,z],i)=>{
    const [u,v]=ring[(i+1)%ring.length]
    return sum+x*v-u*z
  },0)
  const points=area<0?[...ring].reverse():ring
  for(let i=0;i<points.length;i++) {
    const [x,z]=points[i],[a,b]=points[(i+1)%points.length]
    const dx=a-x,dz=b-z,len=Math.hypot(dx,dz)
    if(len<4) continue
    const point=(s,h)=>[x+(dx*s+dz*.07)/len,h,z+(dz*s-dx*.07)/len]
    const strip=(u,v,lo,hi,tint)=>{
      if(hi<=lo) return
      blocks.tint(tint)
      blocks.quad(point(u,lo),point(u,hi),point(v,hi),point(v,lo))
    }
    const end=Math.min(top-.75,base+3.7)
    const n=Math.ceil(len/4)
    for(let j=0;j<n;j++) {
      strip(j*len/n+.17,(j+1)*len/n-.17,base+.45,end,0x386575)
    }
    strip(0,len,end,end+.38,id==='w728888781'?0xa84333:0xe1d4ae)
    strip(0,len,top-.23,top,0xe9e7d9)
  }
}
