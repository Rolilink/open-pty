import registry from '../models/native.json' with {type:'json'}
import {build as baseball} from '../models/casco/beisbol.js'
import {build as football} from '../models/skyline/estadio.js'
// Explicit registry. Pending model folders are never imported by wildcard.
import {build as sanMiguelito} from '../models/skyline/station.js'
import {build as villaZaita} from '../models/casco/station.js'
import {build as skyline} from '../models/skyline/index.js'
import {build as casco} from '../models/casco/index.js'
import {build as americas} from '../models/skyline/bridge.js'
import {build as centenario} from '../models/casco/bridge.js'
import {build as amador} from '../models/amador/index.js'
import {build as pacifico} from '../models/pacifico/index.js'
import {build as arraijan} from '../models/arraijan/index.js'
import {build as locks} from '../models/locks/index.js'
import {build as viejo} from '../models/viejo/index.js'
import {build as tocumen} from '../models/tocumen/index.js'

// The frozen collections are also used for historical checks. Retired
// records cannot claim a footprint or enter the live scene.
const superseded=new Set(registry.map(s=>s.supersedes).filter(Boolean))
export function landmarks(THREE) {
  return [skyline,casco,americas,centenario,amador,pacifico,arraijan,locks,viejo,tocumen,villaZaita,sanMiguelito,baseball,football]
    .flatMap(build=>build(THREE).map(m=>({...m,
      heightBasis:m.heightBasis ?? (build===skyline?'Published height · Wikipedia':'Model estimate'),
      retired:m.replaces?.some(id=>superseded.has(id)) ?? false,
      replaces:m.replaces?.some(id=>superseded.has(id)) ? [] : m.replaces||[],
      suppressedRoads:[...m.replacesRoads||[],...m.replacesFootways||[]]
    })))
}
