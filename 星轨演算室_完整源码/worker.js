let py;
async function init(){
 const base='https://orbit.invalid/'
 const data=self.files
 self.fetch=async url=>{
   const k=String(url).split('/').pop()
   if(!data[k])throw Error(k)
   return new Response(Uint8Array.from(atob(data[k]),c=>c.charCodeAt(0)),{headers:{'Content-Type':k.endsWith('wasm')?'application/wasm':'application/octet-stream'}})
 }
 const vm=await loadPyodide({indexURL:base})
 vm.unpackArchive(await(await fetch(base+'engine.zip')).arrayBuffer(),'zip')
 vm.runPython(self.bridge)
 return vm
}
self.onmessage=async e=>{
 try{
  py??=init(); const vm=await py
  if(e.data==='boot'){postMessage({ready:true});return}
  const f=vm.globals.get('solve')
  const r=JSON.parse(f(JSON.stringify(e.data)))
  f.destroy()
  postMessage(r)
 }catch(ex){postMessage({error:String(ex).slice(-520)})}
}
