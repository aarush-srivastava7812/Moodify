import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {performance} from 'node:perf_hooks'
import {baseline,parseList,match,csv} from '../site/demo.mjs'
const songs=JSON.parse(readFileSync(new URL('../site/catalog.json',import.meta.url)))
const run=q=>baseline(songs,q,songs)
assert.equal(new Set(songs.map(s=>s.title)).size,songs.length)
assert.deepEqual(parseList(csv(songs)),songs.map(({title,artist})=>({title,artist})))
assert.equal(parseList('["Time",{"title":"Yellow"}]').length,2)
assert.throws(()=>parseList('Time\n'.repeat(501)))
assert.throws(()=>run('happy, no mystery'))
assert.equal(match(parseList('Time\nTime\nMissing'),songs).songs.length,1)
for(const [query,blocked] of [['calm, no title "Yellow"',s=>s.title==='Yellow'],['calm, no artist "Coldplay"',s=>s.artist==='Coldplay'],['energetic, no rap',s=>!s.absent.includes('rap')],['calm, no instrumental',s=>!s.absent.includes('instrumental')],['sukoon wale hindi gaane',s=>!s.tags.some(t=>['calm','hindi'].includes(t))]]){
  const results=run(query)
  assert.ok(results.length && !results.some(blocked),query)
}
for(const n of [65,500]){
  const input=Array.from({length:n},(_,i)=>songs[i%songs.length].title).join('\n')
  const durations=[]
  for(let i=0;i<105;i++){
    const start=performance.now()
    const {songs:pool}=match(parseList(input),songs)
    const result=baseline(pool,'energetic, no rap',songs)
    if(i>=5) durations.push(performance.now()-start)
    assert.equal(pool.length,65)
    assert.deepEqual(result,run('energetic, no rap'))
  }
  durations.sort((a,b)=>a-b)
  console.log(JSON.stringify({node:process.version,rows:n,unique:65,matches:run('energetic, no rap').length,median_ms:+((durations[49]+durations[50])/2).toFixed(3),p95_ms:+durations[94].toFixed(3)}))
}
