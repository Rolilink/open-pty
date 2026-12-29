// Static hosting does not consistently set Content-Encoding for glTF.
// A gzip sidecar is optional. Keep the exact .glb/.bin available to
// engines and browsers without streaming decompression.
export async function binary(url,bytes,fetcher=fetch) {
  const compressed=typeof DecompressionStream==='function'
  let r=await fetcher(compressed?url+'.gz':url)
  if(compressed && r.status===404)r=await fetcher(url)
  if(!r.ok)throw Error('Cannot load '+url)
  const raw=await r.arrayBuffer()
  // A host may already have sent Content-Encoding: gzip.
  if(raw.byteLength===bytes)return raw
  const head=new Uint8Array(raw,0,Math.min(2,raw.byteLength))
  if(!compressed || head[0]!==31 || head[1]!==139)throw Error('Unexpected size for '+url)
  const stream=new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))
  const expanded=await new Response(stream).arrayBuffer()
  if(expanded.byteLength!==bytes)throw Error('Wrong uncompressed size for '+url)
  return expanded
}
