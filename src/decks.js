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
      bridge: true,
      piers: [],
      footway: row.highway === 'footway',
    }
  })
  return {ways, ties: data.ties}
}
