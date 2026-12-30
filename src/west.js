import {calidoniaFurniture} from './calidonia.js'
import {basilicaApproach,basilicaAvenue,basilicaAxis,basilicaFurniture,basilicaJunctions} from './basilica_streets.js'

// OSM surface ways cross the roof of the two Sur tunnels. Keep the
// boulevard on the upper level while the carriageways use the cut below.
const surface=new Set([82306572,49863694,372145818,557494942,1255797902,
  1255797903,1255797904,1255797905,1256322636,1256322639,380786876,1247022977])
// Taper the remaining generic surfaces to the estimated Balboa ramp
// toes. Target elevations include the generic pavement lift in geometry.js.
const toes=new Map([
  [82306593,[366.06,-936.23,10.605,11]],[1257548739,[374.37,-939.05,10.377,11]],
  [557494941,[429.16,-715.52,11.22,11]],[1360885009,[392.73,-707.71,11.291,11]],
  [147607966,[434.69,-750.37,13.54,9]]
])
const fraction=t=>Math.min(1,Math.max(0,t))
export function streetLevel(id,base) {
  if(toes.has(id)) {
    const [u,v,y,width]=toes.get(id)
    return (x,z)=>{
      const t=fraction((Math.hypot(x-u,z-v)-6)/55)
      return (y-.32-width*.015)*(1-t)+base(x,z)*t
    }
  }
  if(id===1422723354)return (x,z)=>10.45-.485+.841*fraction((-z-686.19)/21.52)
  if(id===1262198714)return (x,z)=>11.22-.47+2.32*fraction((-z-715.52)/34.85)
  if(id===82306588)return (x,z)=>{
    const deck=14.543-.47-1.003*fraction((z+764.34)/13.97)
    const t=fraction((-z-768.34)/92)
    return deck*(1-t)+base(x,z)*t
  }
  // Short streets tagged bridge over the stream continue at the lower
  // boulevard level. Other crossings retain their independent upper deck.
  if(id===41311771 || id===788601013) return (x,z)=>base(x,z)-3.515
  if(id===1592547421)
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
const twoLane=new Set([559463923,1327078385,1327078384,1317721362,1317721363,1427235712,778634929])
const threeLane=new Set([1327078387,1327078386,1427235708,1317721364,1317721365,1264159361,29425218])
export function carriagewayWidth(id,width) {
  return twoLane.has(id)?8:threeLane.has(id)?9.6:width
}
const streets=new Set([28878221,380227012,...twoLane,...threeLane,28878111,28878137,561329246,860209444,1262591444,1327078383,858710467,1238068612,1257919935,622468068,
  1242057342,81947016,179974185,559475654,620373457,81815705,563407934,
  152176395,619873990,41311771,788601013,619857261,788601014,
  559521694,619857254,619857262,619857276,153759587,153759595,152179557,176421634,
  661585263,673890174,673890175,673890176,673890177,82306585,82306593,1257548739,
  82306605,619201450,619201451,1256641183,82306577,82306588,49155782])
// The two one-way roads below Parque Urracá are each tagged with
// three lanes. Preserve the mapped axes and road lift on both approaches
// and the two-lane link. Paint spacing and widths are illustrative.
// The source register for each park section lists the OSM revisions.
// Retain the concrete mainline and use a darker finish for service aisles.
const cintaRoads=new Map([
  [74465916,2],[82306586,2],[82306614,2],[146688135,1],[146815247,1],
  [146815253,1],[146815255,3],[146990186,4],[557454116,3],[557461654,2],
  [973188771,1],[1124504384,3],[1294569978,3],[1319742645,3],[1319742646,4],
  [1327549852,3],[1377884487,3],[1497619022,1],[1575137197,3]
])
const cintaAisles=new Set([
  146689182,254291778,146815248,146815249,254291782,695657283,695657284,
  695657285,695657286,695657287,700954095,700954096,700954097,146689227,
  146689229,1000607624,1000607625
])
const balboaLanes=new Map([
  [1227045733,3],[1329449551,3],[1262198713,3],[1327549851,3],
  [1124504382,3],[1318180629,3],[697805214,3],[146688137,2],
  // Balboa near YOO and Hilton. OSM ways v5, v1, v2 and v6 respectively.
  [1124504383,3],[1327549853,3],[1575137198,3],[146688136,2],
  // Calidonia. Only one-way carriageways with explicit OSM lane counts.
  [82306606,3],[73332664,3],[1422723353,3],[265170931,3],
  [74465920,2],[82106782,2],[1422723375,4],[1422723374,4],[1422723373,4]
])
// Junctions from the dated Panama extract, including nodes simplified out
// of the display axes. The along-road paint clearances are estimates.
const calle41Avenues=new Map([
  [28878053,[0x686e71,[
    [-1423.8527,-524.4368,7], // n317440935
    [-1447.4406,-481.7337,6], // n317443963
    [-1472.4251,-438.4998,4], // n12242533599
    [-1485.0603,-415.9261,6], // n317440987
    [-1521.1955,-351.7775,6], // n317441107
    [-1546.7408,-306.6634,4], // n14391581537
    [-1553.2289,-295.2051,4], // n14391581544
    [-1558.4303,-286.0363,6]  // n317441105
  ]]],
  [386989162,[0xaaa49a,[
    [-1449.2111,-224.1882,6], // n317441102
    [-1411.8113,-290.1064,6], // n317441114
    [-1375.4782,-354.1665,6], // n317441010
    [-1337.5946,-418.2266,6], // n317440938
    [-1310.6307,-483.8462,6]  // n4993058164
  ]]]
])
// Hatillo junctions from the 26 Dec 2026 Geofabrik Panama extract.
// © OpenStreetMap contributors, ODbL 1.0. Axes and widths are from
// the display tiles. Widths, dash dimensions and clearances are estimates.
const hatilloJustoJunctions=[
  [-1560.6187,-28.9553,5.5], // n317441450, Calle 35
  [-1550.5127,-46.7179,4],   // n14411107988, driveway w1583849125
  [-1533.8637,-75.9718,4],   // n14411107987, driveway w1583849125
  [-1523.7357,-93.7675,5.5], // n3903298865, Calle 36
  [-1487.1387,-158.0931,5.5] // n317441222, Calle 37
]
const hatilloCubaJunctions=[
  [-1632.944,-155.8036,4.5], // n317441292, Calle 36: at a display vertex
  [-1669.2991,-90.9693,4.5]  // n5631428552, Calle 35: omitted from the display axis
]

// Avenida Central, Geofabrik Panama 26 Dec 2026.
// © OpenStreetMap contributors, ODbL 1.0. Junction clearances are estimates.
// Project the checked nodes onto the display axis without bending the ribbon.
const perejilJoins=new Map([
  [148286758,[-1645.0733,-516.8385,5]], // n1613904556
  [37958761,[-1700.8376,-443.7202,5]]   // n445828802
])
const perejilCentral=new Map([
  [618626190,[
    [-1627.8305,-538.8481,6], // n3869437695
    perejilJoins.get(148286758)
  ]],
  [618626191,[perejilJoins.get(148286758),perejilJoins.get(37958761)]],
  [1427235705,[
    perejilJoins.get(37958761),
    [-1761.5504,-367.9032,3], // n14403007102
    [-1765.7071,-362.7049,4.5], // n445828803
    [-1788.9871,-332.9201,6], // n317441229
    [-1804.5915,-318.5419,3], // n14298232429
    [-1820.5477,-303.7435,3.5], // n14298232416
    [-1846.17,-279.9533,9] // n317441290
  ]]
])

// Hospital block, Geofabrik Panama 26 Dec 2026.
// © OpenStreetMap contributors, ODbL 1.0. Paint setbacks are estimates.
const hospitalPeruJunctions=[
  [-1666.5059,-346.889,6],  // n317441104, Calle 38
  [-1643.8527,-385.8205,4], // n14391581557, service way
  [-1628.6003,-412.044,6],  // n317441196, Calle 39 Este
  [-1593.8067,-469.6229,4], // n14282121371, service way
  [-1592.4211,-471.9787,7]  // n317444625, Perú continuation and link
]

function markedAvenue(batch,points,width,y,ground,lanes,crossing,shoulders=1.36,junctions=[],pavement=0x707b80,dashStart=2,bendGap=0) {
  if(shoulders) {
    batch.tint(0xb7bcb6)
    batch.street(points,width+shoulders,y-.08,ground,.09,true)
  }
  batch.tint(pavement)
  batch.street(points,width,y,ground,.09,true)
  avenueDashes(batch,points,width,y,ground,lanes,crossing,junctions,dashStart,bendGap)
}
function avenueDashes(batch,points,width,y,ground,lanes,crossing,junctions,dashStart=2,bendGap=0) {
  // Carry dash phase through bends. End at junctions instead of drawing
  // lines across them. Short segments still keep the original curb.
  batch.tint(0xf2edda)
  let offset=0
  for(let i=1;i<points.length;i++) {
    const [x,z]=points[i-1],[a,b]=points[i]
    const d=Math.hypot(a-x,b-z)
    if(!d) continue
    const at=(u,v)=>{
      const east=x+((a-x)*u-(b-z)*v)/d,south=z+((b-z)*u+(a-x)*v)/d
      return [east,ground(east,south)+y+.055,south]
    }
    for(let start=dashStart-offset;start<d;start+=9) {
      // Both segments of Perú meet Calle 32 at their shared endpoint.
      const gap=crossing==null?bendGap:4.5
      const lo=Math.max(i===1?4:gap,start)
      const hi=Math.min(d-(i===points.length-1?4:gap),start+3.2)
      if(hi-lo<.25 || (i===1 && crossing!=null && lo<crossing+2 && hi>crossing-2)) continue
      // Keep the full strip continuous. Skip dashes whose extent reaches a side road.
      if(junctions.some(([u,v,r])=>{
        const s=((u-x)*(a-x)+(v-z)*(b-z))/d
        return lo<s+r && hi>s-r && Math.abs((u-x)*(b-z)-(v-z)*(a-x))<=r*d
      })) continue
      for(let lane=1;lane<lanes;lane++) {
        const s=(lane/lanes-.5)*width
        batch.quad(at(lo,s+.085),at(hi,s+.085),at(hi,s-.085),at(lo,s-.085))
      }
    }
    offset=(offset+d)%9
  }
}

// Avenida Perú at the archive. The historical crossing faces the gate
// in Garrido's 2016 view. Its present condition and width are unknown.
// Keep it illustrative and leave intersection and driveway edges clear.
function peru(batch,points,width,y,ground) {
  const [[x,z],[u,v]]=points
  const length=Math.hypot(u-x,v-z), dx=(u-x)/length, dz=(v-z)/length
  const p=(along,across)=>[x+dx*along-dz*across,z+dz*along+dx*across]
  const gate=(-1962.328-x)*dx+(140.906-z)*dz
  markedAvenue(batch,points,width,y,ground,2,gate)
  const half=width/2
  // Taper the public paving into the entrances. The substrate in the
  // GLBs is local ground, while a generic road runs higher in the viewer.
  const at=(d,s)=>{
    const [a,b]=p(d,s)
    const height=y+.055-Math.max(0,Math.abs(s)-half)*.059
    return [a,ground(a,b)+height,b]
  }
  function band(tint,lo,hi,left,right) {
    batch.tint(tint)
    for(let a=lo;a<hi;a+=2.5) {
      const b=Math.min(hi,a+2.5)
      for(let l=left;l<right;l+=1.25) {
        const r=Math.min(l+1.25,right)
        batch.quad(at(a,r),at(b,r),at(b,l),at(a,l))
      }
    }
  }
  for(const side of [-1,1]) {
    const edge=side*half
    const outer=side*(half+8.1)
    band(0xc6c1b2,6,length-6,Math.min(edge,outer),Math.max(edge,outer))
    // Low grass verges along the archive's planted frontage.
    if(side===-1) {
      for(const [a,b] of [[9,gate-3.3],[gate+3.3,length-9]]) {
        const turf=(d,s)=>{const q=at(d,s);q[1]+=.048;return q}
        batch.tint(0x699059)
        for(let k=a;k<b;k+=1.25) {
          const j=Math.min(k+1.25,b)
          batch.quad(turf(k,edge-2.2),turf(j,edge-2.2),turf(j,edge-3.8),turf(k,edge-3.8))
        }
      }
    }
  }
  batch.tint(0xf5f2df)
  for(let j=-5;j<=5;j++) {
    const s=j*.85
    batch.street([p(gate-1.8,s),p(gate+1.8,s)],.46,y+.079,ground,0,true)
  }
}

// Rounded to 0.01 mm from the park plan. Checked against its full precision
// cut points without shipping all the source geometry to the browser.
export const promenadeCuts = {
  499546982: [-853.52791,-292.36848],
  147097595: [-854.84751,-293.70843]
}

// OSM surfaces in Calidonia. Colours are estimates. None of these
// residential segments has a lane count, so leave them unstriped.
const calidoniaSurfaces=new Map([
  [589716807,0x686e71],                                  // Calle 35
  [380228814,0x686e71],[386987699,0x686e71],              // Calle 36, asphalt
  [28878157,0xaaa49a],                                   // Calle 36, concrete
  [380227015,0x686e71],[28878318,0x686e71],              // Calle 37
  [28878456,0xaaa49a],[28878447,0x686e71]                // Calle 41
])

// Geofabrik Panama, 26 Dec 2026. © OpenStreetMap contributors, ODbL 1.0.
// The optional third value is the display width of the adjoining road or
// footway, used to match its pavement lift. The mapped vertices are in metres.
const calle34Axes=new Map([
  [265035155,[
    [-1598.4363,37.4827,9], // n317441505
    [-1576.4759,50.0138,4], // n14431580626
    [-1549.589,65.3541,4],  // n14431580640
    [-1533.2479,74.6778,4], // n14431580642
    [-1494.0776,97.0303],   // n317442450
    [-1486.4459,100.293],   // n3873491147
    [-1469.654,110.2803,4], // n1600334124
    [-1447.9355,122.568,4], // n3835739960
    [-1345.4243,180.8105],  // n14430784764
    [-1336.8358,185.6106,10] // n3835739959
  ]],
  [28878225,[
    [-1442.0962,308.6874,10], // n317441665
    [-1469.0382,293.5904,4],  // n14316687992
    [-1476.4279,289.4428,4],  // n14316751828
    [-1565.5122,239.5286],    // n3873491145
    [-1574.5735,234.2972],    // n317442379
    [-1677.7225,176.7736,9]   // n247116280
  ]],
  [146798984,[
    [-1441.6894,66.0952],
    [-1432.738,70.674,2], // n11403494729, w696991672
    [-1411.6684,80.5175],
    [-1376.237,84.8752],
    [-1354.4305,89.6642]
  ]],
  [834009786,[
    [-1472.1172,1.106],
    [-1453.2689,11.8896,2], // n11403494730, w696991672
    [-1428.3834,25.0843],
    [-1424.7105,30.7913],
    [-1425.6672,37.4384],
    [-1426.7339,39.3518],   // n14431702394, w1586631586
    [-1441.6894,66.0952]
  ]],
  [1586631586,[
    [-1426.7339,39.3518],   // n14431702394, w834009786
    [-1422.3022,41.2099,2], // n14431702397, w696991672
    [-1417.7605,43.1233],
    [-1391.0056,45.7999]
  ]]
])

// Avenida México, Geofabrik Panama 26 Dec 2026.
// © OpenStreetMap contributors, ODbL 1.0. Exact mapped vertices in tile metres.
// At shared highway nodes the third and fourth values are estimated
// paint and grade clearances (radius in metres, then pavement lift delta).
const mexicoAxes=new Map([
  [384052614,[ // v6, one-way, two lanes, asphalt
    [-1905.6841,820.9138,7,-.012], // n1902419906
    [-1898.5693,818.558],         // n3873491136, bend
    [-1863.7207,758.3358,5.5,-.012], // n3873491137
    [-1826.4859,694.4084,6.5,.018],  // n3873491138
    [-1789.8669,630.4589,5.5,-.012], // n3873491139
    [-1752.3351,564.5075,5.5,-.012], // n3873491140
    [-1713.8907,498.5782,5.5,-.012], // n3873491141
    [-1677.9755,434.4739,5.5,-.012], // n3873491142
    [-1639.344,369.4737,5.5,-.012],  // n3873491143
    [-1602.0103,304.2302,5.5,-.012], // n3873491144
    [-1565.5122,239.5286,5.5,0],    // n3873491145, Calle 33
    [-1526.6389,174.5394,5.5,-.012], // n3873569201, Ecuador
    [-1522.5701,166.1006,5.5,-.012], // n3873491146, Ecuador
    [-1486.4459,100.293,5.5,0]      // n3873491147, Calle 34
  ]],
  [380231546,[ // v8, one-way, lane count and surface untagged
    [-1494.0776,97.0303,5.5,0],     // n317442450, Calle 34
    [-1530.9826,161.201,5.5,-.012],  // n317442448, Ecuador
    [-1535.9971,169.3191,5.5,-.012], // n3873569200, Ecuador
    [-1574.5735,234.2972,5.5,0],     // n317442379, Calle 33
    [-1610.5437,298.9213,5.5,-.012], // n317442447
    [-1649.516,363.9105,5.5,-.012],  // n317442446
    [-1686.9598,429.2978,5.5,-.012], // n317442463
    [-1722.6331,493.0482,5.5,-.012], // n317442445
    [-1737.7205,520.1454,4,-.021],  // n11357405026, service mouth
    [-1760.2418,560.5922,5.5,-.012], // n956345230
    [-1798.1914,624.9067,5.5,-.012], // n956345248
    [-1834.8984,689.5088,6.5,.018],  // n317442678
    [-1872.2432,753.1154,7,-.012]   // n317442599
  ]]
])

// Eight mapped trunks lie between these one-way streets. Estimate two
// planting beds in the gap between the 7 m pavements. Their limits are
// for display only. The other seven trees are outside these beds.
function mexicoBeds(batch,ground) {
  const east=mexicoAxes.get(384052614),west=mexicoAxes.get(380231546)
  for(const [i,j,from,to] of [[9,3,30,49],[12,0,9,68.5]]) {
    const [x,z]=east[i],[u,v]=east[i+1],[a,b]=west[j],[c,d]=west[j+1]
    const length=Math.hypot(u-x,v-z),dx=(u-x)/length,dz=(v-z)/length
    const opposite=Math.hypot(c-a,d-b),nx=(d-b)/opposite,nz=(a-c)/opposite
    const sections=Math.ceil((to-from)/1.4)
    let last
    for(let k=0;k<=sections;k++){
      const s=from+(to-from)*k/sections,px=x+s*dx,pz=z+s*dz
      // Intersect each cross section with both offset lines. Chamfer
      // the tips and sample the displayed ground under every vertex.
      const setback=3.54+(k===0||k===sections ? .25 : 0)
      const across=((px-a)*nx+(pz-b)*nz-setback)/(dx*nz-dz*nx)
      const point=(w,h)=>{
        const X=px+dz*w,Z=pz-dx*w
        return [X,ground(X,Z)+h,Z]
      }
      const rim=Math.min(.11,(across-setback)*.043)
      const row=[point(setback,.18),point(setback,.52),point(setback+rim,.55),
                 point(setback+rim,.49),point(across-rim,.49),point(across-rim,.55),
                 point(across,.52),point(across,.18)]
      if(last){
        for(let h=0;h<7;h++){
          batch.tint(h===3?0x759044:h===1||h===5?0xe5b94c:0xb38539)
          batch.quad(last[h],row[h],row[h+1],last[h+1])
        }
      }
      if(!k||k===sections){
        batch.tint(0xb38539)
        const cap=k?[...row].reverse():row
        batch.quad(cap[0],cap[1],cap[2],cap[3])
        batch.quad(cap[0],cap[3],cap[4],cap[7])
        batch.quad(cap[4],cap[5],cap[6],cap[7])
      }
      last=row
    }
  }
}

function mexicoPavement(batch,id,axis,width,y,ground) {
  const points=axis.map(([x,z])=>[x,z])
  const joins=axis.filter(p=>p.length===4)
  const grade=(x,z)=>{
    let lift=0
    for(const [u,v,r,delta] of joins) {
      const shift=delta*fraction(1-(Math.hypot(x-u,z-v)-r)/4)
      if(Math.abs(shift)>Math.abs(lift)) lift=shift
    }
    return ground(x,z)+lift
  }
  // Retain the existing 7 m pavement and 9 m verge estimates. At the
  // crossings, keep the modeled grade within centimetres of the adjacent
  // ribbon. Small offsets give overlapping finishes a consistent order.
  batch.tint(0xabaea6)
  batch.street(points,width+2,y-.08,grade,.09,true)
  if(id===384052614) {
    mexicoBeds(batch,ground)
    markedAvenue(batch,points,width,y,grade,2,null,0,joins,0x686e71,2,1)
  } else {
    // Match the adjacent palette as a display estimate.
    batch.tint(0x686e71)
    batch.street(points,width,y,grade,.09,true)
  }
}

function calle34Pavement(batch,axis,width,y,ground) {
  const joins=axis.filter(p=>p.length===3)
  const grade=(x,z)=>{
    let lift=0
    for(const [u,v,joinWidth] of joins) {
      const reach=joinWidth===2?3.7:joinWidth===4?4:6
      const taper=joinWidth===2?.8:reach
      const blend=1-fraction((Math.hypot(x-u,z-v)-reach)/taper)
      // Give asphalt priority over pale service ends at seven mouths.
      // The two independent terrain meshes differ by up to 16 mm here.
      const offset=width===7&&joinWidth===4?.024:0
      const delta=(.015*(joinWidth-width)+offset)*blend
      if(Math.abs(delta)>Math.abs(lift)) lift=delta
    }
    return ground(x,z)+lift
  }
  const asphalt=width>=7
  if(asphalt) {
    batch.tint(0xabaea6)
    batch.street(axis,width+2,y-.08,grade,.09,true)
  }
  // Keep the service ways' generic finish where the surface is untagged.
  batch.tint(asphalt?0x686e71:0xf4efe2)
  batch.street(axis,width,y,grade,asphalt?.09:.16,true)
}

// C1, w1568657988 v1 and facade edge 7 of w386567270 v4.
// Geofabrik Panama, 26 Dec 2026. © OpenStreetMap contributors, ODbL 1.0.
// The width and 18 cm setback are paving estimates.
function mundialDriveway(batch,points,y,ground) {
  const [fx,fz]=[-1063.8208,-277.3762]
  const ex=-1053.7148-fx,ez=-294.8844-fz,length=Math.hypot(ex,ez)
  const clearance=([x,z])=>(ex*(z-fz)-ez*(x-fx))/length-.18
  const between=(a,b,t)=>a.map((v,i)=>v+(b[i]-v)*t)
  const normals=points.slice(1).map(([x,z],i)=>{
    const [u,v]=points[i],d=Math.hypot(x-u,z-v)
    return [(v-z)/d,(x-u)/d]
  })
  // Share mitered sections at bends and keep the axis as a mesh edge.
  const rows=points.map(([x,z],i)=>{
    const [ax,az]=normals[Math.max(0,i-1)]
    const [bx,bz]=normals[Math.min(i,normals.length-1)]
    const scale=1+ax*bx+az*bz
    const edge=w=>[x+w*(ax+bx)/scale,z+w*(az+bz)/scale]
    return [edge(1.85),[x,z],edge(-2.15)]
  })
  // Taper the display lift over the approach. A uniform 38 cm lift
  // would leave a step next to the estimated 2 cm threshold lip.
  // Keep the original lift at the two mouths on Avenida Balboa.
  const vertex=([x,z])=>{
    const radius=Math.hypot(x-fx-ex/2,z-fz-ez/2)
    const blend=Math.max(0,Math.min(1,(radius-3.5)/7))
    return [x,ground(x,z)+.02+(y-.02)*blend,z]
  }
  batch.tint(0xf4efe2)
  for(let i=1;i<rows.length;i++) {
    const a=rows[i-1],b=rows[i]
    const count=Math.ceil(Math.hypot(b[1][0]-a[1][0],b[1][1]-a[1][1])/1.5)
    let prev=a
    for(let j=1;j<=count;j++) {
      const next=j===count?b:a.map((p,k)=>between(p,b[k],j/count))
      for(let side=0;side<2;side++) {
        const face=[prev[side],next[side],next[side+1],prev[side+1]]
        // Clip in plan before sampling terrain, including new edge vertices.
        const clipped=[]
        for(let k=0;k<face.length;k++) {
          const p=face[k],q=face[(k+1)%face.length]
          const u=clearance(p),v=clearance(q)
          if(u>=0) clipped.push(p)
          if((u<0 && v>0) || (u>0 && v<0)) clipped.push(between(p,q,u/(u-v)))
        }
        const vertices=clipped.map(vertex)
        for(let k=1;k+1<vertices.length;k++) batch.triangle(vertices[0],vertices[k],vertices[k+1])
      }
      prev=next
    }
  }
}

// Sky Business Center w385314616 faces three through lanes and a
// one-way service slip. The centre lines are only 4 m apart. Trim the
// inferred edges and the painted lines against supporting lines along
// the actual footprint. Keep the mapped paths and the through markings.
function shopEdge(batch,id) {
  const line=id===1124504384?x=>-612.42+.18*(x-110.54):
    id===1315956188?x=>-614.28-.078*(x-226.37):x=>-610.52+.08*(x-133.77)
  const frontage=Object.create(batch)
  frontage.quad=function(...vertices){
    const clipped=[]
    let a=vertices.at(-1),u=a[2]-line(a[0])
    for(const b of vertices){
      const v=b[2]-line(b[0])
      if((u<0)!==(v<0)){
        const t=u/(u-v)
        clipped.push(a.map((n,i)=>n+(b[i]-n)*t))
      }
      if(v>=0)clipped.push(b)
      a=b
      u=v
    }
    for(let i=2;i<clipped.length;i++)this.triangle(clipped[0],clipped[i-1],clipped[i])
  }
  return frontage
}

export function blockStreet(batch,id,points,width,y,ground) {
  if(id===1294569980||id===1315956188){
    const edge=shopEdge(batch,id)
    edge.tint(0x818584)
    edge.street(points,3.15,y+.035,ground,.08,true)
    return true
  }
  if(id===1124504384||id===1294569978){
    markedAvenue(shopEdge(batch,id),points,9.35,y,ground,cintaRoads.get(id),null,.54,[],0x686e71)
    return true
  }
  calidoniaFurniture(batch,id,points,ground)
  // Service drives w793806352 v3 and w1211499197 v3 are both tagged
  // one-way and paving stones. Reuse the mapped points and road height.
  if(id===793806352||id===1211499197){
    batch.tint(0xb3afa3)
    batch.street(points,width+.52,y-.042,ground,.115,true)
    batch.tint(0x797877)
    batch.street(points,width,y,ground,.105,true)
    for(let i=1;i<points.length;i++){
      const [x,z]=points[i-1],[u,v]=points[i]
      const l=Math.hypot(u-x,v-z),dx=(u-x)/l,dz=(v-z)/l
      for(let s=1.15;s<l-1;s+=.72){
        const q=k=>[x+dx*s+dz*k,z+dz*s-dx*k]
        batch.tint(0x93938f)
        batch.street([q(-width*.493),q(width*.493)],.032,y+.019,ground,.008,true)
      }
    }
    return true
  }
  // Original additions in this branch are dedicated under CC0 1.0.
  if(id===basilicaAvenue) {
    // w619834155 v8 tags three lanes, one-way and asphalt.
    markedAvenue(batch,basilicaAxis(points),width,y,ground,3,null,2,basilicaJunctions,0x686e71)
    basilicaFurniture(batch,ground)
    return true
  }
  if(basilicaApproach(batch,id,points,width,y,ground)) return true
  if(id===1568657988) {
    mundialDriveway(batch,points,y,ground)
    return true
  }
  const mexicoAxis=mexicoAxes.get(id)
  if(mexicoAxis) {
    mexicoPavement(batch,id,mexicoAxis,width,y,ground)
    return true
  }
  const calle34Axis=calle34Axes.get(id)
  if(calle34Axis) {
    calle34Pavement(batch,calle34Axis,width,y,ground)
    return true
  }
  if(id===619834152) {
    // Retain all five measured vertices, including the two service mouths.
    const axis=hospitalPeruJunctions.map(([x,z])=>[x,z])
    markedAvenue(batch,axis,width,y,ground,3,null,2,hospitalPeruJunctions,0x686e71)
    return true
  }
  // The 10 m continuation and the link overlap the end of Perú. Keep
  // a consistent paving colour and recess the continuation by 12 mm at
  // the join to prevent coincident surfaces flickering at eye level.
  // The continuation is untagged for surface. Its finish is an estimate.
  if(id===383633280 || id===387000970) {
    const [ax,az]=points[0]
    const continuation=id===383633280
    const base=continuation?(x,z)=>ground(x,z)-.012*(1-fraction((Math.hypot(x-ax,z-az)-6)/6)):ground
    if(continuation) {
      batch.tint(0xb7bcb6)
      batch.street(points,width+2,y-.08,base,.09,true)
    }
    batch.tint(0x686e71)
    batch.street(points,width,y,base,.09,true)
    return true
  }
  if(id===28878129 || id===1581295577) {
    const calle38=id===28878129
    const [ax,az]=points[0],[bx,bz]=points.at(-1)
    const blend=distance=>1-fraction((distance-6)/6)
    // The viewer's lift follows the tile width. Tie into Perú (10 m)
    // and Cuba (9 m), then return to the existing lift away from each mouth.
    // Sit the driveway 2 mm below Cuba where the two surfaces overlap.
    const cubaLift=(9-width)*.015-(calle38?0:.002)
    const startLift=calle38?(10-width)*.015:cubaLift
    const approach=(x,z)=>ground(x,z)+Math.max(
      startLift*blend(Math.hypot(x-ax,z-az)),
      cubaLift*blend(Math.hypot(x-bx,z-bz))
    )
    if(calle38) markedAvenue(batch,points,width,y,approach,1,null,2,[],0x686e71)
    else {
      batch.tint(0xf4efe2)
      batch.street(points,width,y,approach,.09,true)
    }
    return true
  }
  const centralJunctions=perejilCentral.get(id)
  if(centralJunctions) {
    markedAvenue(batch,points,width,y,ground,3,null,2,centralJunctions,0x686e71)
    return true
  }
  const perejilJoin=perejilJoins.get(id)
  if(perejilJoin) {
    const [u,v]=perejilJoin
    // Match the 10 m road's lift across the mouth, then return to the
    // existing side-street grade. The blend distances are estimates.
    const approach=(x,z)=>ground(x,z)+.015*(10-width)*(1-fraction((Math.hypot(x-u,z-v)-6)/6))
    markedAvenue(batch,points,width,y,approach,1,null,2,[],0x686e71)
    return true
  }
  const avenue=calle41Avenues.get(id)
  if(avenue) {
    const [pavement,junctions]=avenue
    // Use the existing 9 m road plus its 2 m verge for the four lanes.
    // Keep the tile's original lift and its junction ties.
    // The dash phase fits a full set between the two Cuba driveway mouths.
    markedAvenue(batch,points,width+2,y,ground,4,null,0,junctions,pavement,2.2)
    return true
  }
  if(id===265048833) {
    // Calle 42 has two mapped lanes. Both internal intersections need
    // a gap even though n14431382476 is absent from the simplified axis.
    // Dash lengths, shoulders and distances clear of a junction are estimates.
    markedAvenue(batch,points,width,y,ground,2,null,1.36,[
      [-1224.5485,-475.2193,3.5], // service way w1586573196
      [-1175.0084,-463.1638,5.5]  // Calle República de Bolivia
    ])
    return true
  }
  if(id===380227016 || id===561329249 || id===1568657973) {
    // Keep the side streets and the rear parking aisle unstriped.
    markedAvenue(batch,points,width,y,ground,1,null,id===1568657973?.68:1.36)
    return true
  }
  if(id===179816301 || id===223218418) {
    // The residential streets at Parque Porras retain 7 m display widths.
    // Avoid implying marked crossings on Calle 34 Este (both tagged no).
    markedAvenue(batch,points,width,y,ground,1,null)
    if(id===223218418) {
      // Calle de la Concordia, n12242458359. The markings are tagged.
      // The tile simplifies this entire way to two points. Project onto
      // that single rendered segment. Bar dimensions are estimates.
      const [[x,z],[u,v]]=points
      const len=Math.hypot(u-x,v-z),dx=(u-x)/len,dz=(v-z)/len
      const s=(-1828.2014-x)*dx+(-45.2247-z)*dz
      const point=(along,r)=>[x+along*dx-r*dz,z+along*dz+r*dx]
      batch.tint(0xfff6da)
      for(let i=0;i<8;i++) {
        const r=(i-3.5)*.84
        batch.street([point(s-1.16,r),point(s+1.16,r)],.42,y+.028,ground,0,true)
      }
    }
    return true
  }
  if(id===265035144 || calidoniaSurfaces.has(id)) {
    // Keep the original ribbons and grade. Justo has four tagged lanes.
    batch.tint(0xabaea6)
    batch.street(points,width+2,y-.08,ground)
    batch.tint(calidoniaSurfaces.get(id) ?? 0x686e71)
    batch.street(points,width,y,ground)
    if(id===265035144) avenueDashes(batch,points,width,y,ground,4,null,hatilloJustoJunctions)
    return true
  }
  if(id===702927500 || id===619834153) {
    // OSM lanes tags on w702927500 (Perú, 2) and w619834153 (Cuba, 3).
    // Leave the four crossing nodes without markings tags undecorated.
    markedAvenue(batch,points,width,y,ground,id===702927500?2:3,null,1.36,
      id===619834153?hatilloCubaJunctions:[])
    return true
  }
  if(id===1569787857) {
    // Mapped entrance of Palacio de España. Stop the path just beneath
    // the threshold to keep the ribbon out of the hall.
    const [front,walk]=points,dx=walk[0]-front[0],dz=walk[1]-front[1]
    const d=Math.hypot(dx,dz)
    const p=t=>[front[0]+t*dx/d,front[1]+t*dz/d]
    const deck=(x,z)=>{
      const along=(x-front[0])*dx/d+(z-front[1])*dz/d
      const blend=fraction(along/(d-1))
      // Estimated landing in espana.plan.json, less 12 mm for clearance.
      return (18.083-.012)*(1-blend)+(ground(x,z)+y-.015)*blend
    }
    batch.tint(0xe8d8bf)
    batch.street([p(-.04),p(d-1),walk],1.86,0,deck,0,true)
    return true
  }
  if(id===1224666127 || id===1034557646) {
    // Service aisle and approach at the Cinta Costera car park. Retain
    // the 4 m ribbon and its existing grade over the Blender underlay.
    batch.tint(0x616569)
    batch.street(points,width,y,ground)
    return true
  }
  if(id===1583834304) {
    // The Calle 32 driveway runs 1.52 m from the Balboa 32 outline.
    // Keep its centreline and grade, with 12 cm of model clearance
    // instead of carrying the generic 4 m service strip into the wall.
    batch.tint(0xf4efe2)
    batch.street(points,Math.min(width,2.8),y,ground,.09,true)
    return true
  }
  if(id===264349667) {
    // The Balboa crossing scene includes both lane crossings and the
    // landing to 1.6 m past the turn at n6521715176. See balboasur.py.
    const join=points.findIndex(([x,z])=>Math.hypot(x+1511.5404,z-426.2673)<.05)
    if(join<0 || join+1>=points.length)return false
    const [[x,z],...tail]=points.slice(join)
    const dx=tail[0][0]-x,dz=tail[0][1]-z,k=1.6/Math.hypot(dx,dz)
    batch.tint(0xf4efe2)
    // Sink the first pair of vertices 12 mm under the landing. The
    // first subdivided quad returns to grade without coplanar surfaces.
    const apron=(u,v)=>ground(u,v)-(Math.hypot(u-x,v-z)<2.1 ? .012 : 0)
    batch.street([[x+dx*k,z+dz*k],...tail],width,y,apron,.09,true)
    return true
  }
  if(id===380227014 || id===384060298) {
    // One lane per carriageway. The separate Ecuador Blender median and
    // south footway follow the same ground and need no centre-line paint.
    markedAvenue(batch,points,width,y,ground,1,null,1)
    return true
  }
  if(id===499546982 || id===147097595) {
    // These two paths run all the way into Bella Vista. Continue the
    // flat tile ribbons only as far as the Calidonia boundary, where
    // the paired Blender strips take over. See cinta.plan.json / clip.
    const bike=id===499546982
    const cut=promenadeCuts[id]
    const rest=points.filter(([,z])=>z<cut[1])
    batch.tint(0xf4efe2)
    batch.street(bike?[...rest,cut]:[cut,...rest],width,y,ground,.09,true)
    return true
  }
  if(id===1587007436) {
    peru(batch,points,width,y,ground)
    return true
  }
  if(cintaRoads.has(id)) {
    const n=cintaRoads.get(id)
    const concrete=id===146990186||id===1319742646
    markedAvenue(batch,points,width,y,ground,n,null,concrete?.5:.68,[],concrete?0x878e8e:0x686e71)
    return true
  }
  if(cintaAisles.has(id)) {
    batch.tint(0x757c7e)
    batch.street(points,width,y,ground,.22,true)
    return true
  }
  if(balboaLanes.has(id)) {
    // Leave room for the south bridge approach beside the four-lane bend.
    const shoulders=id===1422723374 ? .74 : 1.36
    markedAvenue(batch,points,width,y,ground,balboaLanes.get(id),null,shoulders)
    return true
  }
  // The residential ribbons end at The Point. The default overshoot
  // clips the podium, including where Boyd ends on a footprint node.
  // Keep the centreline tips and skew only the two terminal edges.
  if(id===550788058 || id===180575162) {
    const boyd=id===550788058
    const [[x,z],...rest]=boyd ? [...points].reverse() : points
    const dx=rest[0][0]-x,dz=rest[0][1]-z,length=Math.hypot(dx,dz)
    const at=(d,s)=>[x+(dx*d-dz*s)/length,z+(dz*d+dx*s)/length]
    // Only 3.76 m from the Lewis axis to w336197257 at the bend.
    // Keep the nominal lanes and use a narrow curb for the first three segments.
    const curb=boyd ? width+2 : width+.24
    for(const [w,h,color] of [[curb,y-.08,0xabaea6],[width,y,0xf4efe2]]) {
      batch.tint(color)
      const vertex=(d,s)=>{
        const [u,v]=at(d,s)
        return [u,ground(u,v)+h,v]
      }
      // Offsets are estimated in metres along the segment per metre across.
      const skew=boyd ? -.12 : .22
      const r=w/2
      batch.quad(vertex(skew*r,r),vertex(5,r),vertex(5,-r),vertex(-skew*r,-r))
      if(!boyd && w===curb && rest.length>3) {
        batch.street([at(5,0),...rest.slice(0,3)],w,h,ground)
        batch.street(rest.slice(2),width+2,h,ground)
      } else batch.street([at(5,0),...rest],w,h,ground)
    }
    return true
  }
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
