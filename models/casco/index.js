import { masonry } from './geometry.js'
import { merced, sanJose } from './san-felipe.js'
import { cathedral } from './cathedral.js'
import { theatre, municipal, museum, palace } from './civic.js'

const osm = 'https://www.openstreetmap.org/'
const commons = 'https://commons.wikimedia.org/wiki/File:'
const wiki = 'https://es.wikipedia.org/wiki/'

// Mapped plan anchors, local +Z yaw from south towards east, OSM IDs,
// and open architectural references. See README for credits and estimates.
const sites = [
  [cathedral, 'Catedral Basílica Santa María la Antigua', 8.9526245, -79.5353488, 85.45,
    ['w140348509'], [commons+'Catedral_panama.jpg', commons+'Catedral_de_Panama.jpg', wiki+'Catedral_de_Panam%C3%A1']],
  [theatre, 'Teatro Nacional', 8.9528096, -79.5331013, 175.6,
    ['w140348512'], [osm+'node/14292072420', commons+'Teatro_Nacional_Panam%C3%A1.jpg', wiki+'Teatro_Nacional_de_Panam%C3%A1']],
  [municipal, 'Palacio Municipal', 8.9519771, -79.5349439, 174.9,
    ['w301268537'], [commons+'Palacio_Municipal_Panam%C3%A1.jpg']],
  [museum, 'Museo del Canal Interoceánico de Panamá', 8.9518095, -79.5346679, 174.6,
    ['r2389829','w140461896'], [commons+'Museo_del_Canal_02.jpg']],
  [palace, 'Palacio Nacional', 8.9524557, -79.5331373, -4.4,
    ['w140348512'], [commons+'Palacio_de_Gobierno_-_Sede_del_Ministerio_de_Gobierno_de_Panam%C3%A1.jpg',
      commons+'National_Palace_of_the_Ministry_of_Government_and_Justice_in_Panama%27s_Old_Town.jpg']],
  [merced, 'Iglesia de Nuestra Señora de la Merced', 8.9527168, -79.5365828, -99.5,
    ['w301268556','w1590457489','w1590457490'], [commons+'Iglesia_de_la_Merced_Panam%C3%A1.jpg',
      commons+'Iglesia_Nuestra_Se%C3%B1ora_de_La_Merced_en_Panam%C3%A1.JPG', wiki+'Iglesia_de_la_Merced_(Panam%C3%A1)']],
  [sanJose, 'Iglesia de San José', 8.9513820, -79.5360096, 174.3,
    ['w157401240'], [commons+'Iglesia_de_San_Jos%C3%A9_en_el_Casco_Antiguo.JPG',
      commons+'Iglesia_de_San_Jos%C3%A9_CascoViejo.jpg']]
]

export function build(THREE) {
  return sites.map(([draw,name,lat,lon,yaw,ids,refs]) => {
    const g = masonry(THREE,yaw)
    draw(g)
    const object = g.finish(name)
    // Keep the mapped plan anchor fixed when eaves or the annex shift
    // the visual center. Local scale at 8.95 N, in meters per degree.
    const geometry = object.children[0].geometry
    const center = geometry.boundingBox.getCenter(new THREE.Vector3())
    geometry.translate(-center.x,0,-center.z)
    const heightM = Math.round(geometry.boundingBox.max.y*100)/100
    const sources = ids.map(id=>osm+(id[0]==='w'?'way/':'relation/')+id.slice(1))
    return {name,lat:lat-center.z/110600,lon:lon+center.x/109980,
      object,heightM,replaces:[...ids],sources:[...sources,...refs]}
  })
}
