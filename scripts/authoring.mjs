// Node-based authoring checks inspect the historical catalogue too.
// Never import this entry point into the viewer.
import rows from '../models/native.json' with {type:'json'}

export default rows.map(site=>({...site,url:new URL('../'+site.export,import.meta.url)}))
