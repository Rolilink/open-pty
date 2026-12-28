import { masonry } from '../casco/geometry.js'
import { chambers } from './chambers.js'
import { visitor } from './visitor.js'

const osm = 'https://www.openstreetmap.org/'
const photos = 'https://commons.wikimedia.org/wiki/File:'
const ways = (...ids) => ids.map(id=>osm+'way/'+id)

const sites = [
  {
    name: 'Centro de Visitantes de Miraflores',
    draw: visitor, yaw: 45.3, replaces: ['w388289618'],
    sources: [
      ...ways(388289618), osm+'node/1538872772',
      photos+'Miraflores_visitor_center.agr.jpg',
      photos+'Centro_de_Visitantes_de_Miraflores.JPG',
      photos+'Miraflores_Lock_observation_decks_2006_34.JPG',
      photos+'Viewing_Platform_Miraflores_Locks.jpg',
      photos+'Entering_the_Lock.jpg',
      ...ways(263823743,263823744)
    ]
  },
  {
    name: 'Esclusas de Miraflores y casa de control',
    draw: chambers, yaw: 44.2, replaces: ['w516775942'],
    sources: [
      ...ways(516775942),
      'https://pancanal.com/en/design-of-the-locks/',
      photos+'Desniveles_en_Esclusas_de_Miraflores.JPG',
      photos+'Locked_In_-_Miraflores_Locks.jpg',
      photos+'Closing_of_the_Gate_-_Miraflores_Locks.jpg',
      photos+'Crane,_Mule,_and_Ship.jpg',
      photos+'View_of_the_Miraflores_Locks_of_the_Panama_Canal_from_the_Observation_Deck_of_the_Visitor%27s_Center.jpg',
      ...ways(69545329,69545345,854668042,854668044,69546000,69546001,
        69963271,206283729,206283728,206283727,69545427,69545326),
      ...ways(69545367,388579628,834061611,835872436,1201833026,1113404210,1113404207,1201833025)
    ]
  }
]

// Both local grids start at the same WGS84 point. Bake rotation before
// centering so that the geographic shift includes asymmetric projections.
export function build(THREE) {
  return sites.map(({name,draw,yaw,replaces,sources})=>{
    const g = masonry(THREE,yaw)
    draw(g)
    const object = g.finish(name)
    const mesh = object.children[0]
    mesh.name = name+' · exterior'
    const geometry = mesh.geometry
    const center = geometry.boundingBox.getCenter(new THREE.Vector3())
    geometry.translate(-center.x,0,-center.z)
    return {
      name, object, lat:8.9968-center.z/110601, lon:-79.59165+center.x/109967,
      heightM: Math.round(geometry.boundingBox.max.y*100)/100,
      heightBasis: 'Model estimate', replaces:[...replaces], sources:[...sources]
    }
  })
}
