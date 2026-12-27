import * as T from 'three'

// Batch by material, keeping the feature at the end of each triangle range
// for picking. Points are [east, south] throughout.
class Batch {
  position = []
  color = []
  records = []
  tint(hex) { this.rgb = new T.Color(hex).toArray() }
  triangle(a,b,c) {
    this.position.push(...a,...b,...c)
    this.color.push(...this.rgb,...this.rgb,...this.rgb)
  }
  quad(a,b,c,d) {
    this.triangle(a,b,c)
    this.triangle(a,c,d)
  }
  polygon(rings,y,base,roof) {
    const paths = rings.map(r => r.map(([x,z]) => new T.Vector2(x,z)))
    const triangles = T.ShapeUtils.triangulateShape(paths[0],paths.slice(1))
    const verts = paths.flat().map(p=>[p.x,y,p.y])
    const wall = this.rgb
    if (roof) this.tint(roof)
    for (const [a,b,c] of triangles) this.triangle(verts[c],verts[b],verts[a])
    this.rgb = wall
    if (base == null) return
    paths.forEach((path,i) => {
      if (T.ShapeUtils.isClockWise(path) === (i===0)) path.reverse()
      let prev = path.at(-1)
      for (const p of path) {
        this.quad([prev.x,base,prev.y],[prev.x,y,prev.y],[p.x,y,p.y],[p.x,base,p.y])
        prev = p
      }
    })
  }
  street(points,width,y) {
    for (let i=1;i<points.length;i++) {
      const [x,z] = points[i-1], [u,v] = points[i]
      const size = Math.hypot(u-x,v-z)
      if (!size) continue
      const dx = (u-x)*width/(size*2), dz = (v-z)*width/(size*2)
      this.quad([x-dz-dx*.24,y,z+dx-dz*.24],[u-dz+dx*.24,y,v+dx+dz*.24],
                [u+dz+dx*.24,y,v-dx+dz*.24],[x+dz-dx*.24,y,z-dx-dz*.24])
    }
  }
  mesh(material) {
    const geometry = new T.BufferGeometry()
    geometry.setAttribute('position',new T.Float32BufferAttribute(this.position,3))
    geometry.setAttribute('color',new T.Float32BufferAttribute(this.color,3))
    geometry.computeVertexNormals()
    const mesh = new T.Mesh(geometry,material)
    mesh.receiveShadow = true
    mesh.userData.records = this.records
    return mesh
  }
}

const ground = new T.MeshLambertMaterial({vertexColors:true})
const facade = new T.MeshLambertMaterial({vertexColors:true})
facade.onBeforeCompile = shader => {
  shader.vertexShader = 'varying vec3 local;\n'+shader.vertexShader.replace('#include <begin_vertex>',
    '#include <begin_vertex>\nlocal=position;')
  shader.fragmentShader = 'varying vec3 local;\n'+shader.fragmentShader.replace('#include <color_fragment>',`
    #include <color_fragment>
    if(abs(normalize(vNormal).y)<0.5) {
      float high = smoothstep(4.,18.,local.y);
      float floorY = local.y/3.2;
      float bands = smoothstep(.14,.2,fract(floorY))*(1.-smoothstep(.83,.9,fract(floorY)));
      float glass = mix(bands,.67,smoothstep(.16,.44,length(vec2(dFdx(floorY),dFdy(floorY)))));
      diffuseColor.rgb *= mix(vec3(1.),vec3(.29,.56,.68),glass*high);
      diffuseColor.rgb *= .72+.28*smoothstep(0.,12.,local.y);
    }
  `)
}
const palette = [0xfaf5e6,0xe1e9e4,0xf7ead6,0xe6d9cb,0xf5f3ed,0xd5e2e4]

export function tileMeshes(data,replaced) {
  const site = new Batch(), blocks = new Batch()
  site.tint(0xc6caba)
  data.land.forEach(r=>site.polygon(r,0,-3))
  site.tint(0x83b58b)
  data.green.forEach(r=>site.polygon(r,.12))
  site.tint(0x419ba8)
  data.water.forEach(r=>site.polygon(r,.2))
  for (const [,width,bridge,points] of data.roads) {
    const y = bridge ? 4 : .32+width*.015
    if (width>=7) {
      site.tint(0xabaea6)
      site.street(points,width+2,y-.08)
    }
    site.tint(width>=9 ? 0xfff6da : 0xf4efe2)
    site.street(points,width,y)
  }
  for (const [ref,h,source,rings] of data.buildings) {
    if (replaced.has(ref)) continue
    blocks.tint(palette[Number(ref.slice(1))%palette.length])
    // Warm roof palette in the old town, illustrative only.
    const [x,z] = rings[0][0]
    const casco = x>-2140 && x< -1230 && z>1710 && z<2320 && h<25
    const roof = casco ? [0xcc8870,0xc68b75,0xe6b89e,0xe2b499][Number(ref.slice(1))%4] : null
    blocks.polygon(rings,h,0,roof)
    blocks.records.push({end:blocks.position.length/9,ref,h,source})
  }
  const buildings = blocks.mesh(facade)
  buildings.castShadow = true
  return [site.mesh(ground), buildings]
}

export function ocean() {
  const material = new T.ShaderMaterial({
    vertexShader:`
      varying vec3 p;
      void main(){
        p = (modelMatrix*vec4(position,1.)).xyz;
        gl_Position = projectionMatrix * viewMatrix * vec4(p,1.);
      }`,
    fragmentShader:`
      varying vec3 p;
      void main(){
        float d = length(cameraPosition-p);
        float angle = normalize(cameraPosition-p).y;
        float a = sin(p.z*.68 + sin(p.x*.083 + p.z*.21)*2. + sin(p.z*.193)*3.);
        float b = sin(p.x*.32 + p.z*1.55 + 2.*sin(p.x*.17+p.z*.39));
        float glint = smoothstep(1.4,2.,a+b)*(1.-smoothstep(180.,1900.,d));
        vec3 water = mix(vec3(.025,.34,.39),vec3(.013,.18,.255),smoothstep(.05,.7,angle));
        water += .058*glint+.004*sin(p.z*.18+sin(p.x*.045)*4.)*(1.-smoothstep(300.,1400.,d));
        gl_FragColor = vec4(mix(water,vec3(.72,.87,.89),smoothstep(1500.,11500.,d)),1.);
        #include <colorspace_fragment>
      }`
  })
  const mesh = new T.Mesh(new T.PlaneGeometry(90000,90000),material)
  mesh.rotation.x = -Math.PI/2
  mesh.position.y = -1.4
  return mesh
}
