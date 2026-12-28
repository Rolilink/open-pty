// X east, Z south. The renderer applies the geographic offset after build().
import { masonry } from '../casco/geometry.js'
import { church, gazebo } from './parque.js'
import { library, municipal, station } from './civic.js'

const osm = 'https://www.openstreetmap.org/'
const plaza = 'https://commons.wikimedia.org/wiki/File:Arraijan,_Panama_-_panoramio.jpg'

// For mapped buildings the anchor is the midpoint of the street/plaza edge.
// Positive yaw turns local +Z toward east. Coordinates use the city manifest scale.
const sites = [
  {
    name: 'Iglesia San Nicolás de Bari', draw: church,
    lon: -79.65336865, lat: 8.9516364, yaw: -10.24837, way: 604103611,
    refs: [plaza],
  },
  {
    name: 'Biblioteca Pública Lucas Bárcenas', draw: library,
    lon: -79.653135, lat: 8.9511008, yaw: 166.38164, way: 1427816620,
    refs: ['https://files.sicultura.gob.pa/espacios-culturales/bibliotecas-archivos-historicos/biblioteca-publica-lucas-barcena'],
  },
  // The renderer blends nearby terrain pads in order. Finish the plaza
  // with the central pad to limit grade changes across both buildings.
  {
    name: 'Glorieta del Parque Central', draw: gazebo,
    lon: -79.653397, lat: 8.9514013, yaw: -11.66211,
    refs: [osm + 'way/604103610', plaza],
  },
  {
    name: 'Edificio Municipal de Arraiján', draw: municipal,
    lon: -79.65425435, lat: 8.9535059, yaw: 131.34348, way: 604103613,
    refs: ['https://www.gacetaoficial.gob.pa/storage/gacetas/2023/09/29865_A/100463.pdf#page=2',
      'https://www.tvn-2.com/nacionales/municipio-arraijan-avanza-proceso-traslado_1_2204572.html'],
  },
  {
    name: 'Estación de Bomberos Julio A. Martínez', draw: station,
    lon: -79.6544623, lat: 8.9535889, yaw: 125.84348,
    refs: [osm + 'node/5733044006',
      'https://www.bomberos.gob.pa/estaciones/estaciones/estacion-arraijan-julio-a-martinez/',
      'https://www.bomberos.gob.pa/wp-content/uploads/2023/09/boletin-informativo-agosto-2023.pdf#page=20'],
  },
]

export function build(THREE) {
  return sites.map(({name, draw, lon, lat, yaw, way, refs}) => {
    const g = masonry(THREE, yaw)
    draw(g)
    const object = g.finish(name)
    const geometry = object.children[0].geometry
    const center = geometry.boundingBox.getCenter(new THREE.Vector3())
    geometry.translate(-center.x, 0, -center.z)
    return {
      name, object,
      lon: lon + center.x / 109967,
      lat: lat - center.z / 110601,
      heightM: Math.round(geometry.boundingBox.max.y * 100) / 100,
      heightBasis: 'Model estimate',
      replaces: way ? ['w' + way] : [],
      sources: way ? [osm + 'way/' + way, ...refs] : [...refs],
    }
  })
}
