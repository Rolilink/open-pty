import {canalStructure} from '../scripts/block_roads.mjs'

// Independent mapped continuations. Supply ties to makeTerrain and add
// each returned id to the tile suppression set. Keep these out of the
// terrain cuts so the Américas approaches retain their normal tile lift.
export function roadDecks(data) {
  const ids = new Set()
  const ways = data.ways.map(row => {
    if (ids.has(row.id)) throw Error(`Duplicate deck way ${row.id}`)
    ids.add(row.id)
    return {
      ...row,
      deckRef: {id:row.id,name:row.name,version:row.version,footway:row.highway==='footway'},
      // The two Américas road halves share a double centre line. The
      // narrow outer walkways have a much darker finish than city paths.
      // The Américas model supplies the parapets around both walks.
      openRail: canalStructure(row.id)==='americas',
      doubleYellow: row.id===863696429 || row.id===147612377,
      walkTint: row.id===1294803418 || row.id===1294803421 ? 0x746f68 : undefined,
      bridge: true,
      piers: [],
      footway: row.highway === 'footway',
    }
  })
  return {ways, ties: data.ties}
}
