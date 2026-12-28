// Plans © OpenStreetMap contributors (ODbL). See README for estimates and photo credits.
import { masonry } from '../casco/geometry.js'
import { terminal } from './terminal.js'
import { hangar } from './hangar.js'

const osm = 'https://www.openstreetmap.org/way/'
const commons = 'https://commons.wikimedia.org/wiki/File:'
const tour = 'nasa-pilots-and-panamanian-flight-students-tour-wb-57f-aircraft-after-flight-exercise'
const hangarSources = [
  commons + 'Howardafb-panama.jpg',
  'https://www.dvidshub.net/image/9949426/' + tour,
  'https://www.dvidshub.net/image/9949446/' + tour,
]

// City manifest scale in metres per degree, X east and Z south.
const east = 109967, south = 110601

// Rear left, front left, front right, rear right in the drawing frame.
// Retain the skew in the individual outlines, particularly way 30902970.
const halls = [
  {
    id: 30902966, location: 'norte',
    corners: [[-79.5960033,8.9171578],[-79.5964839,8.9166246],[-79.5957886,8.9160128],[-79.5953079,8.916546]],
    roof: 0xd5d4cd, opening: 0.28, slot: true,
  },
  {
    id: 30902968, location: 'oeste',
    corners: [[-79.5964657,8.9153443],[-79.5972553,8.9153528],[-79.5972725,8.914454],[-79.5964828,8.9144455]],
    roof: 0xc9cbc8, opening: 0,
  },
  {
    id: 30902970, location: 'centro-sur',
    corners: [[-79.5964142,8.9132584],[-79.5958649,8.9126902],[-79.5952469,8.9132584],[-79.5958134,8.9138265]],
    roof: 0xd8d6cd, opening: 0.46,
  },
  {
    id: 30902972, location: 'sureste',
    corners: [[-79.5954431,8.9121925],[-79.5949461,8.9116883],[-79.5942614,8.912347],[-79.5947587,8.9128513]],
    roof: 0xd2d4d1, opening: 0.55, slot: true,
  },
]

function record(T, object, id, lat, lon, sources) {
  // Shift the geographic origin by exactly the same amount as the bounds
  // center. This matters for the terminal's asymmetric canopy and returns.
  const geometry = object.children[0].geometry
  geometry.computeBoundingBox()
  const center = geometry.boundingBox.getCenter(new T.Vector3())
  geometry.translate(-center.x, 0, -center.z)
  return {
    name: object.name, object, lat: lat - center.z / south, lon: lon + center.x / east,
    heightM: Math.round(geometry.boundingBox.max.y * 100) / 100,
    heightBasis: 'Model estimate', replaces: ['w' + id], sources: [osm + id, ...sources],
  }
}

function buildHangar(T, site) {
  const [lon, lat] = site.corners[0]
  const [a,b,c,d] = site.corners.map(([x,y]) => new T.Vector2((x-lon)*east,(lat-y)*south))
  const width = (a.distanceTo(d) + b.distanceTo(c)) / 2
  const depth = (a.distanceTo(b) + c.distanceTo(d)) / 2
  const g = masonry(T, 0)
  hangar(g, width, depth, site)
  const object = g.finish('Howard · Hangar ' + site.location)
  const geometry = object.children[0].geometry
  const position = geometry.attributes.position
  const left = new T.Vector2(), right = new T.Vector2()
  for (let i = 0; i < position.count; i++) {
    const u = position.getX(i) / width + 0.5
    const v = position.getZ(i) / depth + 0.5
    left.lerpVectors(a, b, v).lerp(right.lerpVectors(d, c, v), u)
    position.setXYZ(i, left.x, position.getY(i), left.y)
  }
  geometry.computeVertexNormals()
  geometry.computeBoundingSphere()
  return record(T, object, site.id, lat, lon, hangarSources)
}

export function build(THREE) {
  const g = masonry(THREE, 90.29)
  terminal(g)
  const name = 'Aeropuerto Internacional Panamá Pacífico · Terminal de pasajeros'
  return [
    record(THREE, g.finish(name), 573290163, 8.91961691, -79.59505311, [
      osm + '794429001', osm + '880950819',
      commons + 'Entrada_Aeropuerto_Internacional_Panam%C3%A1_Pac%C3%ADfico_-_2025.jpg',
    ]),
    ...halls.map(site => buildHangar(THREE, site)),
  ]
}
