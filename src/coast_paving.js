// SPDX-License-Identifier: CC0-1.0
import register from './coast-paving.json' with {type:'json'}

const surfaceTint = {
  asphalt: 0x656763,
  concrete: 0xa7a399,
  'concrete:lanes': 0xa7a399,
  'concrete:plates': 0xa7a399,
  paved: 0x9c9385,
  paving_stones: 0xb09a82,
  'paving_stones:lanes': 0xb09a82,
  sett: 0x93867a,
  brick: 0x9f6454,
}
const estimatedTint = {
  'brick-tone': surfaceTint.brick,
  'paving-tone': surfaceTint.paving_stones,
  'warm-grey': 0x77736b,
}

const tints = new Map()
for (const {osmSurfaces, estimatedTones} of Object.values(register.districts)) {
  for (const [id, surface] of Object.entries(osmSurfaces)) {
    tints.set(Number(id), surfaceTint[surface])
  }
  for (const [id, tone] of Object.entries(estimatedTones)) {
    tints.set(Number(id), estimatedTint[tone])
  }
}

export function coastPavingTint(id) {
  return tints.get(id)
}
