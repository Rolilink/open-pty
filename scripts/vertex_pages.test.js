import assert from 'node:assert/strict'
import test from 'node:test'
import {VertexPages} from '../src/vertex_pages.js'

const pageSize = 9 * 1024

test('empty buffers finish to an exact zero-length attribute', () => {
  const pages = new VertexPages()
  assert.equal(pages.length, 0)
  assert.equal(pages.push(), 0)
  assert.equal(pages.get(0), undefined)
  const result = pages.finish()
  assert.deepEqual(result, new Float32Array(0))
  assert.equal(pages.finish(), result)
  assert.throws(() => pages.push(1), /already finished/)
})

test('triangle pushes preserve the old Float32 representation across pages', () => {
  const pages = new VertexPages()
  const original = []
  for (let i = 0; i < 2053; i++) {
    const components = [i + 1/3, i / 7, -0, -i - 0.01, -1e-50, 0.1, 0.5, 1, i * 0.003]
    assert.equal(pages.push(...components), original.push(...components))
  }
  const expected = new Float32Array(original)
  for (const index of [0, 2, pageSize - 1, pageSize, 2 * pageSize, expected.length - 1]) {
    assert.equal(pages.get(index), expected[index])
  }
  const result = pages.finish()
  assert.equal(result.byteLength, result.buffer.byteLength)
  assert.equal(pages.length, expected.length)
  assert.deepEqual(new Uint8Array(result.buffer), new Uint8Array(expected.buffer))
  assert.equal(pages.get(2), -0)
  for (const index of [-1, 1.5, pages.length]) assert.equal(pages.get(index), undefined)
})

test('variable-width writes include a nine-component push crossing a page boundary', () => {
  const pages = new VertexPages()
  const original = []
  const append = (...values) => assert.equal(pages.push(...values), original.push(...values))
  append(...Array.from({length: pageSize - 2}, (_, i) => i / 3))
  append(0.13, 0.26, 0.39, 7, 8, 9, 10, 11, 12)
  append()
  append(13)
  append(14, 15, 16, 17, 18, 19, 20, 21, 22)
  assert.equal(pages.get(pageSize), Math.fround(0.39))
  assert.deepEqual(pages.finish(), new Float32Array(original))
})

test('finish on an exact page boundary excludes unused capacity', () => {
  const pages = new VertexPages()
  for (let i = 0; i < pageSize / 9; i++) pages.push(0, 1, 2, 3, 4, 5, 6, 7, 8)
  const result = pages.finish()
  assert.equal(result.length, pageSize)
  assert.equal(result.buffer.byteLength, pageSize * Float32Array.BYTES_PER_ELEMENT)
  assert.deepEqual(result.slice(-9), new Float32Array([0, 1, 2, 3, 4, 5, 6, 7, 8]))
})
