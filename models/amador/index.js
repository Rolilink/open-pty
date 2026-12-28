import { exterior } from './geometry.js'
import { north, south, east } from './galleries.js'
import { cafe, approach } from './terraces.js'
import { atrium } from './atrium.js'

const osm = 'https://www.openstreetmap.org/way/74450873'
const commons = 'https://commons.wikimedia.org/wiki/File:'
// Principal views for the pick panel. Credits and detail views are in README.md.
const views = [
  'Biomuseooo.jpg',
  'Biomuseo_%2810243255965%29.jpg',
  'Biomuseo_rear_stereo_pair_R.agr_%28cropped%29.jpg',
  'Frank_Gehry%E2%80%99s_Biomuseum.jpg',
  'CintaCostera3_Biomuseo.jpg',
]

export function build(THREE) {
  const g = exterior(THREE)
  north(g)
  south(g)
  east(g)
  atrium(g)
  cafe(g)
  approach(g)
  const name = 'Biomuseo'
  const {object, center, heightM} = g.finish(name)
  // Preserve the way's position after centering the full roof envelope.
  // Plan origin and metres per degree correspond to the Panama city extract.
  return [{
    name, object, heightM, heightBasis: 'Model estimate',
    lat: 8.9325 - center.z / 110601,
    lon: -79.545 + center.x / 109967,
    replaces: ['w74450873'],
    sources: [osm, ...views.map(file => commons + file)],
  }]
}
