// SPDX-License-Identifier: CC0-1.0

// A page holds 1,024 triangles' worth of XYZ or RGB components. Nine-value
// pushes starting from an empty buffer always fit within a single page.
const PAGE_COMPONENTS = 9 * 1024

export class VertexPages {
  #pages = []
  #length = 0
  #finished

  get length() { return this.#length }

  // Like indexing the finished attribute, reads return Float32 values.
  get(index) {
    if (!Number.isInteger(index) || index < 0 || index >= this.#length) return undefined
    if (this.#finished) return this.#finished[index]
    const offset = index % PAGE_COMPONENTS
    return this.#pages[(index - offset) / PAGE_COMPONENTS][offset]
  }

  // Named parameters keep the common triangle write free of a temporary array.
  push(a, b, c, d, e, f, g, h, i) {
    if (this.#finished) throw new Error('Vertex buffer is already finished')
    const count = arguments.length
    if (count === 0) return this.#length

    let offset = this.#length % PAGE_COMPONENTS
    let pageIndex = (this.#length - offset) / PAGE_COMPONENTS
    let page = this.#pages[pageIndex] ??= new Float32Array(PAGE_COMPONENTS)
    if (count === 9 && offset + 9 <= PAGE_COMPONENTS) {
      page[offset] = a
      page[offset + 1] = b
      page[offset + 2] = c
      page[offset + 3] = d
      page[offset + 4] = e
      page[offset + 5] = f
      page[offset + 6] = g
      page[offset + 7] = h
      page[offset + 8] = i
    } else {
      for (let component = 0; component < count; component++) {
        if (offset === PAGE_COMPONENTS) {
          page = this.#pages[++pageIndex] ??= new Float32Array(PAGE_COMPONENTS)
          offset = 0
        }
        page[offset++] = arguments[component]
      }
    }
    this.#length += count
    return this.#length
  }

  // Seal the buffer and discard the scratch pages. Subsequent reads and
  // finish calls use the contiguous result.
  finish() {
    if (this.#finished) return this.#finished
    const result = new Float32Array(this.#length)
    let offset = 0
    for (const page of this.#pages) {
      const remaining = result.length - offset
      result.set(remaining < PAGE_COMPONENTS ? page.subarray(0, remaining) : page, offset)
      offset += PAGE_COMPONENTS
    }
    this.#pages = []
    this.#finished = result
    return result
  }
}
