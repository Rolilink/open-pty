import { meshBuilder } from './mesh.js'
import { canopy } from './roof.js'
import { departures, envelope, sideBuilding } from './facade.js'
import { jetways } from './bridges.js'

const commons = 'https://commons.wikimedia.org/wiki/File:'

export function build(THREE) {
  const main = meshBuilder(THREE)
  envelope(main)
  canopy(main)
  departures(main)
  jetways(main)

  const side = meshBuilder(THREE)
  sideBuilding(side)
  return [
    main.finish('Aeropuerto Internacional de Tocumen · Terminal 2 y conector', 553554329, [
      'https://www.post-tensioning.org/Portals/13/Files/PDFs/Project_Database/Tocumen.pdf',
      'https://www.grupoaluman.com/es/proyectos/aeropuerto-internacional-tocumen/',
      'https://zeta.com.pa/noticias-del-dia/2658-terminal-2-del-aeropuerto-internacional-de-tocumen-avances-y-complementos-de-la-obra-constructiva',
      commons+'Aeropuerto_de_Tocumen_en_Panam%C3%A1_en_2025_01.jpg',
      commons+'Copa_Airlines_aircraft_parked_at_Tocumen_Terminal_2.jpg',
      commons+'Tocumen_Airport_Terminal_2_interior.jpg',
      'https://www.openstreetmap.org/way/883757255',
      'https://www.openstreetmap.org/#map=17/9.0630/-79.3900',
    ], 'Approximate height · Post-Tensioning Institute'),
    side.finish('Tocumen · Anexo junto al conector', 1311648675, [
      'https://download.geofabrik.de/central-america/panama.html',
    ], 'Model estimate'),
  ]
}
