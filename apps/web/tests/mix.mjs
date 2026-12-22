import assert from 'node:assert/strict'
import {renderMix} from '../explorer/audio.mjs'
const buffer=x=>({length:x.length,numberOfChannels:1,sampleRate:16000,getChannelData:()=>Float32Array.from(x)})
const parts={a:buffer([1,-1,.5]),b:buffer([-.5,.5,0])}
const result=new DataView(await renderMix(parts,{a:.5,b:1}).arrayBuffer())
assert.equal(result.getUint32(24,true),16000)
assert.equal(result.getUint32(40,true),6)
assert.equal(result.getInt16(44,true),0)
assert.equal(result.getInt16(46,true),0)
assert.equal(result.getInt16(48,true),8192)
assert.throws(()=>renderMix(parts,{a:0,b:0}),/Unmute/)
console.log('WAV timing, level, cancellation and mute checks passed')
