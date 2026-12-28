import {stoneMap} from './stone.js'
import {masonry} from './masonry.js'
import {terrin, alarcon, domingo} from './plaza.js'
import {tower} from './tower.js'
import {cathedral, cabildo} from './cathedral.js'

const patronato='https://www.patronatopanamaviejo.org/'
const guide=patronato+'sitio-arqueologico/'
const sosa=patronato+'docs/PANAMA_LA_VIEJA_2019.pdf#page='
const archaeology='https://manglar.uninorte.edu.co/bitstream/handle/10584/10096/9789587893281%20eArqueolog%C3%ADa-Catedral%20de%20Panam%C3%A1.pdf?isAllowed=y&sequence=1#page=85'
const photo=file=>'https://commons.wikimedia.org/wiki/File:'+encodeURIComponent(file)
const way=id=>'https://www.openstreetmap.org/way/'+id
const node=id=>'https://www.openstreetmap.org/node/'+id

// Only the two building=yes ways produce default building extrusions.
// The other ways are outlines or wall centrelines and remain sources only.
export function build(THREE) {
  const map=stoneMap(THREE)
  function site(draw,name,ids,refs) {
    const g=masonry(THREE,map)
    draw(g)
    return {...g.finish(name),replaces:ids.map(id=>'w'+id),sources:[...ids.map(way),...refs]}
  }
  return [
    site(tower,'Torre de la Catedral de Panamá Viejo',[669457331],[
      archaeology,guide,photo('Frontal_Torre_Panamá_Viejo.JPG'),photo('Vieja_Perspectiva.JPG'),
      photo('Panama_viejo_torre_y_ruina.jpg'),photo('Torre_de_la_Catedral_DSC07582.JPG'),
      photo('Torre_de_la_Catedral_Panamá_Viejo_desde_adentro.jpg'),
      photo('TORRE_PANAMA_VIEJO_DESDE_EL_CIELO.jpg')]),
    site(cathedral,'Catedral de Nuestra Señora de la Asunción de Panamá Viejo',[],[
      way(669457329),archaeology,guide,photo('Catedral_de_Panamá_Viejo.JPG'),
      photo('Plaza_Mayor_DSC07567.JPG'),photo('Vieja_Perspectiva.JPG'),
      ...[1095209539,1095209540,1095209541,1095209542].map(way)]),
    site(cabildo,'Cabildo de Panamá Viejo',[1095209538],[
      node(1298351996),guide,sosa+59,photo('Cabildo_en_las_ruinas_de_Panamá_Viejo.JPG'),
      photo('Lateral_Torre_Panamá_Viejo.JPG'),...[1263991266,1095209546,1095209548].map(way)]),
    site(terrin,'Casas Terrín',[],[
      node(6269089435),guide,photo('Vista_Aérea_de_las_Casas_Terrín.jpg'),photo('Casas_Terrín.JPG'),
      photo('Arco_en_Panamá_Viejo.jpg'),...[1095209543,1095209544,1095209545].map(way)]),
    site(alarcon,'Casa Alarcón',[],[
      way(669457330),guide,photo('El_pasado_viendo_hacia_el_futuro_(Vista_desde_la_torre_de_Catedral).JPG'),
      photo('Casa_Alarcón_-_Panamá_Viejo.JPG'),...[1095209534,1095209535,1095209536,1095209537].map(way)]),
    site(domingo,'Iglesia y Convento de Santo Domingo de Panamá Viejo',[],[
      way(669457328),guide,sosa+88,photo('Convent_of_Santo_Domingo_in_Old_Panama_site.jpg'),
      photo('Iglesia_y_convento_de_Santo_Domingo_(4).JPG'),
      ...[1095209529,1095209530,1095209531,1095209532,1095209533,1267630727,550789882].map(way)])
  ]
}
