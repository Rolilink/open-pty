// The byte limit applies to the raw decoded response cache. Active scene
// objects, parsed data for the current view and GPU allocations are separate.
export class Pool {
  constructor(read,wake,limit=4*1024*1024){
    Object.assign(this,{read,wake,limit,bytes:0,peak:0,hits:0,retries:0,canceled:0})
    this.cache=new Map()
    this.active=new Map()
    this.current=new Map()
    this.failures=new Map()
    this.decoder=new TextDecoder()
  }
  cacheBytes(id,buffer){
    if(buffer.byteLength>this.limit)return
    while(this.bytes+buffer.byteLength>this.limit){
      const oldest=this.cache.keys().next().value
      this.bytes-=this.cache.get(oldest).byteLength
      this.cache.delete(oldest)
    }
    this.bytes+=buffer.byteLength
    this.cache.set(id,buffer)
  }
  // Map iteration order is the priority supplied by the view.
  sync(keys){
    for(const [id,job] of this.active)if(!keys.has(id)){
      job.abort()
      this.active.delete(id)
      this.canceled++
    }
    for(const list of [this.current,this.failures])
      for(const id of list.keys())if(!keys.has(id))list.delete(id)
    for(const id of keys){
      if(this.current.has(id)||this.active.has(id)||this.failed(id))continue
      const cached=this.cache.get(id)
      if(cached){
        this.cache.delete(id)
        this.cache.set(id,cached)
        this.hits++
        this.current.set(id,JSON.parse(this.decoder.decode(cached)))
        continue
      }
      if(this.active.size===2)continue
      const job=new AbortController()
      this.active.set(id,job)
      this.peak=Math.max(this.peak,this.active.size)
      this.read(id,job.signal).then(buffer=>{
        if(this.active.get(id)!==job)return
        this.current.set(id,JSON.parse(this.decoder.decode(buffer)))
        this.cacheBytes(id,buffer)
        this.failures.delete(id)
      }).catch(()=>{
        if(this.active.get(id)!==job)return
        const count=(this.failures.get(id)??0)+1
        this.failures.set(id,count)
        if(count===1)this.retries++
      }).finally(()=>{
        if(this.active.get(id)===job){
          this.active.delete(id)
          this.wake()
        }
      })
    }
  }
  failed(id){return this.failures.get(id)>=2}
}
