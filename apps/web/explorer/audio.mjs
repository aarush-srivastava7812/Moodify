export function wav(samples,rate){
  const n=samples[0].length, channels=samples.length
  const data=new DataView(new ArrayBuffer(44+2*n*channels))
  const str=(offset,text)=>[...text].forEach((c,i)=>data.setUint8(offset+i,c.charCodeAt(0)))
  const u32=(i,x)=>data.setUint32(i,x,true),u16=(i,x)=>data.setUint16(i,x,true)
  str(0,'RIFF');u32(4,data.byteLength-8);str(8,'WAVEfmt ');u32(16,16)
  u16(20,1);u16(22,channels);u32(24,rate);u32(28,rate*channels*2)
  u16(32,channels*2);u16(34,16);str(36,'data');u32(40,data.byteLength-44)
  let peak=1
  for(const channel of samples)for(const x of channel)peak=Math.max(peak,Math.abs(x))
  let offset=44
  for(let i=0;i<n;i++)for(const channel of samples){
    data.setInt16(offset,Math.round(32767*channel[i]/peak),true);offset+=2
  }
  return new Blob([data],{type:'audio/wav'})
}

export function renderMix(parts,gains){
  const tracks=Object.keys(gains).filter(k=>gains[k]>0)
  if(!tracks.length)throw Error('Unmute a part before saving.')
  const first=parts[tracks[0]]
  const channels=Array.from({length:first.numberOfChannels},(_,c)=>{
    const out=new Float32Array(first.length)
    for(const name of tracks){
      const src=parts[name].getChannelData(c)
      for(let i=0;i<out.length;i++)out[i]+=src[i]*gains[name]
    }
    return out
  })
  return wav(channels,first.sampleRate)
}

export class Deck{
  constructor(ctx,buffers){
    this.ctx=ctx;this.buffers=buffers;this.duration=buffers.Original.duration
    this.offset=0;this.running=false;this.nodes=[];this.loop=null
    this.master=ctx.createGain();this.master.gain.value=.78;this.master.connect(ctx.destination)
  }
  position(){
    if(!this.running)return this.offset
    const t=this.offset+Math.max(0,this.ctx.currentTime-this.start)
    if(this.loop&&t>=this.loop[1])return this.loop[0]+(t-this.loop[0])%(this.loop[1]-this.loop[0])
    return Math.min(t,this.duration)
  }
  pause(){
    this.offset=this.position();this.running=false
    for(const {src,gain} of this.nodes){src.stop();src.disconnect();gain.disconnect()}
    this.nodes=[]
  }
  set(levels){
    this.levels=levels
    for(const {name,gain} of this.nodes)gain.gain.setTargetAtTime(levels[name]||0,this.ctx.currentTime,.008)
  }
  play(t=this.position()){
    this.pause();this.ctx.resume()
    this.offset=t>=this.duration?0:t
    if(this.loop&&(this.offset<this.loop[0]||this.offset>=this.loop[1]))this.offset=this.loop[0]
    this.start=this.ctx.currentTime+.025
    this.nodes=Object.entries(this.buffers).map(([name,buffer])=>{
      const src=this.ctx.createBufferSource(),gain=this.ctx.createGain()
      src.buffer=buffer;gain.gain.value=this.levels[name]||0
      if(this.loop){src.loop=true;[src.loopStart,src.loopEnd]=this.loop}
      src.connect(gain).connect(this.master);src.start(this.start,this.offset)
      return {src,gain,name}
    })
    this.running=true
  }
  seek(t){
    if(this.running)this.play(t)
    else this.offset=t
  }
}
