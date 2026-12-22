export class StreamDeck {
  constructor(url,duration,volume,reportError){
    this.media=new Audio()
    this.media.preload='metadata'
    this.media.volume=volume
    this.original=url
    this.source=url
    this.media.src=url
    this.length=duration
    this.loop=null
    this.onError=reportError
    this.media.onerror=()=>reportError('This audio could not load. Try another song or prepare it locally.')
    this.media.ontimeupdate=()=>this.checkLoop()
    this.media.onended=()=>{if(this.loop)this.play(this.loop[0])}
  }
  get duration(){return Number.isFinite(this.media.duration)?this.media.duration:this.length}
  get running(){return !this.media.paused}
  position(){return this.media.currentTime}
  pause(){this.media.pause()}
  play(t){
    if(t!=null)this.seek(t)
    this.media.play().catch(e=>{if(e.name!=='AbortError')this.onError('Press play to start listening.')})
  }
  seek(t){this.media.currentTime=Math.min(this.duration,Math.max(0,t))}
  checkLoop(){
    if(this.loop&&this.running&&this.position()>=this.loop[1])this.seek(this.loop[0])
  }
  url(levels){
    if(levels.Original)return this.original
    const pairs=Object.entries(levels).filter(([,v])=>v>0)
    if(!pairs.length)return null
    if(pairs.length===1&&pairs[0][1]===1)return '/v1/files/'+this.id+'/'+pairs[0][0]
    return '/v1/mix/'+this.id+'?'+new URLSearchParams(pairs.map(([k,v])=>[k.slice(0,-4),v]))
  }
  set(levels){
    const url=this.url(levels)
    this.media.muted=!url
    if(!url||url===this.source)return
    const at=this.position(),resume=this.running
    this.source=url
    this.media.src=url
    this.seek(at)
    if(resume)this.play()
  }
  dispose(){
    this.pause()
    this.media.onerror=this.media.onended=this.media.ontimeupdate=null
    this.media.removeAttribute('src')
    this.media.load()
    if(this.original.startsWith('blob:'))URL.revokeObjectURL(this.original)
  }
}
