import {StreamDeck} from './stream.mjs'
import {artwork} from './cover.mjs'
import {landscape,spectrum,strip} from './visual.mjs'
const $=id=>document.getElementById(id)
const ctx=new AudioContext()
const reduced=matchMedia('(prefers-reduced-motion: reduce)')
const time=t=>Math.floor(t/60)+':'+String(Math.floor(t%60)).padStart(2,'0')
const colors=['#ffadcb','#ffcc83','#a6d6ff','#c3acf9','#99edd2','#ecf09d']
const labels={'vocals.wav':'Vocals','drums.wav':'Drums','bass.wav':'Bass','other.wav':'Other','piano.wav':'Piano','guitar.wav':'Guitar','harmonic.wav':'Harmonic','percussive.wav':'Percussive'}
const pages=['Mixer','Discover','Beat lab','Piano','Sound art','Games']
const questions=['Did the parts sound clean?','Did you notice something new?','Did the beat feel right?','Do these notes fit?','Does this look like your song?','Was this fun?']
const topics=['separation','discovery','rhythm','harmony','art','discovery']
let deck,r,parts,volumes,tab=0,solo=null,muted=new Set(),original=true
let lastPaint=0,taps=[],lastNote,game,aux=null
const say=text=>{$('notice').hidden=!text;$('notice').textContent=text}
function el(tag,parent,text,cls){
  const node=document.createElement(tag)
  if(text!=null)node.textContent=text
  if(cls)node.className=cls
  parent.append(node);return node
}
function button(parent,text,action,cls){
  const node=el('button',parent,text,cls);node.onclick=action;return node
}
function press(node,on){node.setAttribute('aria-pressed',String(!!on))}
function save(blob,name){
  const a=document.createElement('a')
  a.href=URL.createObjectURL(blob);a.download=name;a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),30000)
}
async function request(url,opts){
  const res=await fetch(url,opts)
  if(!res.ok)throw Error((await res.json().catch(()=>null))?.detail||'Could not load audio')
  return res
}
let current,selection=0,jobId,controller,library=[],ready=[],filter='featured',searchId=0
const saved=new Map(JSON.parse(localStorage.getItem('moodify-saved')||'[]'))
const json=async(url,opts)=> (await request(url,opts)).json()
function list(){
  $('results').replaceChildren()
  for(const item of library){
    const row=el('div',$('results'),null,'song')
    row.dataset.id=item.id
    const select=button(row,'',()=>current?.id===item.id?$('play').click():choose(item,true),'choice')
    select.setAttribute('aria-label','Play '+item.title+' by '+item.artist)
    const cover=el('span',select,null,'cover')
    cover.innerHTML=artwork(item.id)
    const text=el('span',select,null,'info')
    el('b',text,item.title);el('span',text,item.artist)
    el('span',select,time(Math.round(item.duration_s)),'length')
    const heart=button(row,saved.has(item.id)?'♥':'♡',()=>{
      if(saved.has(item.id))saved.delete(item.id)
      else saved.set(item.id,item)
      localStorage.setItem('moodify-saved',JSON.stringify([...saved]))
      if(filter==='liked')browse()
      else{heart.textContent=saved.has(item.id)?'♥':'♡';press(heart,saved.has(item.id))}
    },'heart')
    heart.setAttribute('aria-label','Save '+item.title)
    press(heart,saved.has(item.id))
  }
  highlight()
  if(!library.length)el('p',$('results'),filter==='liked'?'Tap a heart to save a song here.':'No matches. Try a mood like “bright” or an instrument like “sitar”.')
}
function highlight(){
  document.querySelectorAll('.song').forEach(row=>row.classList.toggle('selected',row.dataset.id===current?.id))
}
async function browse(more=false){
  const token=++searchId
  const q=$('search').value.trim()
  for(const id of ['featured','all','liked'])press($(id),filter===id)
  $('more').hidden=true
  if(filter==='all'){
    try{
      const data=await json('/v1/tracks?'+new URLSearchParams({q,offset:more?library.length:0,limit:16}))
      if(token!==searchId)return
      library=more?library.concat(data.items):data.items
      $('count').textContent=data.total.toLocaleString()
      $('more').hidden=library.length>=data.total
    }catch{say('Search is unavailable. Try Studio ready.');return}
  }else{
    library=filter==='liked'?[...saved.values()]:ready
    $('count').textContent=library.length
  }
  $('hint').textContent={featured:'Full songs with mixes ready to play. Search the library for more.',all:'Stream from Incompetech or play a local recording. Choose Isolate instruments to prepare a mix.',liked:'Your saved songs stay in this browser.'}[filter]
  list()
  if(!more)$('results').scrollTo(0,0)
}
let debounce
$('search').oninput=()=>{
  clearTimeout(debounce)
  filter=$('search').value.trim()?'all':'featured'
  debounce=setTimeout(()=>browse(),180)
}
$('search').onkeydown=e=>{if(e.key==='Enter'){clearTimeout(debounce);browse().then(()=>{if(library.length)choose(library[0],true)})}}
for(const id of ['all','featured','liked'])$(id).onclick=()=>{
  clearTimeout(debounce);filter=id;$('search').value='';browse()
}
$('more').onclick=()=>browse(true)
function step(dir){
  const queue=library.length?library:ready
  if(!queue.length)return
  const idx=queue.findIndex(i=>i.id===current?.id)
  choose(queue[idx===-1?0:(idx+dir+queue.length)%queue.length],true)
}
$('next').onclick=()=>step(1)
$('prev').onclick=()=>step(-1)
$('volume').oninput=()=>{if(deck)deck.media.volume=$('volume').value/100}
function stopGame(){if(game){game.stop();game=null}}
function abort(){
  controller?.abort()
  if(jobId)fetch('/v1/jobs/'+jobId,{method:'DELETE'}).catch(()=>{})
  jobId=null
}
function jobUI(message,working=false){
  $('job').hidden=!message
  $('status').textContent=message
  $('cancel').hidden=!working
  $('prepare').hidden=working
}
$('cancel').onclick=()=>{selection++;abort();jobUI('Analysis stopped. You can keep listening.')}
$('prepare').onclick=()=>run(!r&&!current.file?'quick':'studio',selection)
function describe(){
  const bpm=r?.analysis.rhythm.bpm
  $('meta').textContent=[current.artist,bpm?Math.round(bpm)+' BPM':null,r?.analysis.key?.label].filter(Boolean).join('  ·  ')
}
function attach(report){
  r=report;deck.id=r.id
  const rhythm=r.analysis.rhythm
  if(current.tempo?.alternate_beats_s?.length){
    rhythm.detected={beats_s:rhythm.beats_s,downbeats_s:rhythm.downbeats_s,bpm:rhythm.bpm}
    rhythm.beats_s=current.tempo.alternate_beats_s
    rhythm.downbeats_s=rhythm.beats_s.filter((_,i)=>i%4===0)
    rhythm.bpm=current.tempo.publisher_bpm
  }
  parts=[...(r.isolation?.groups[0]||r.stems)].sort((a,b)=>Object.keys(labels).indexOf(a)-Object.keys(labels).indexOf(b))
  const bass=r.moments.find(m=>m.stem==='bass.wav')
  if(bass&&!historyClips.some(i=>i.id===r.id)){
    historyClips.push({name:current.title,id:r.id,start:bass.start_s})
    if(historyClips.length>5)historyClips.shift()
  }
  $('kind').textContent=parts.length?'IN THE STUDIO':'NOW PLAYING'
  $('shortcuts').hidden=!parts.includes('vocals.wav')
  $('json').href='/v1/files/'+r.id+'/analysis.json'
  $('studio').hidden=false
  document.querySelectorAll('nav button').forEach((b,i)=>b.hidden=!parts.length&&[0,1,5].includes(i))
  describe()
  tab=0;reset();show(parts.length?0:2)
  jobUI(parts.length?'':'Want to hear the individual parts? Prepare a mix while you listen.')
}
async function run(mode,token){
  if(token!==selection)return
  $('prepare').textContent='Isolate instruments'
  const signal=controller.signal
  jobUI('Preparing '+current.title+'…',true)
  let job
  try{
    const opts={method:'POST'}
    if(current.file){opts.body=current.file;opts.headers={'Content-Type':'application/octet-stream'}}
    for(let i=0;i<20;i++){
      if(signal.aborted)return
      const res=await fetch(current.analyze+'?mode='+mode,opts)
      if(res.status===429){await new Promise(done=>setTimeout(done,500));continue}
      if(!res.ok)throw Error((await res.json()).detail)
      job=(await res.json()).job;break
    }
    if(!job)throw Error('Another song is still processing. Try again shortly.')
    if(signal.aborted){fetch('/v1/jobs/'+job,{method:'DELETE'});return}
    jobId=job
    while(!signal.aborted){
      const state=await json('/v1/jobs/'+job,{signal})
      if(state.status==='cancelled'||state.status==='failed')throw Error(state.error||'Cancelled')
      if(state.status==='complete'){
        const report=await json(state.export,{signal})
        if(token!==selection)return
        jobId=null
        if(state.track){
          current=state.track
          deck.original=current.audio
          if(deck.media.error){deck.set({Original:1});deck.play()}
          if(state.track.studio&&!ready.some(row=>row.id===current.id)){
            ready.push(current)
            if(filter==='featured')browse()
          }
        }
        attach(report)
        return
      }
      const phase={fetch:'Loading full recording',spectrum:'Finding notes and beats',separation:'Separating rhythm and melody',models:'Listening for instruments',isolation:'Isolating parts',evidence:'Finding highlights'}
      jobUI((phase[state.stage]||'Preparing audio')+' · '+Math.round((state.stage_fraction||0)*100)+'%',true)
      await new Promise(done=>setTimeout(done,400))
    }
  }catch(e){
    if(token===selection){jobId=null;jobUI(e.message||'Could not analyze this recording.');$('prepare').textContent='Retry analysis'}
  }
}
async function choose(item,autoplay){
  const token=++selection
  abort();controller=new AbortController()
  stopGame();deck?.dispose()
  current=item;r=null;parts=[];tab=0
  say('');jobUI('');highlight()
  $('studio').hidden=$('shortcuts').hidden=true
  $('scene').innerHTML=artwork(item.id,true)
  $('kind').textContent='NOW PLAYING';$('title').textContent=item.title
  $('title').classList.toggle('long',item.title.length>24)
  describe()
  $('transport').hidden=false
  $('wave').width=1;view.replaceChildren()
  $('credit').replaceChildren()
  if(item.source?.startsWith('https://')){
    const link=el('a',$('credit'),item.title+' · '+item.artist+' ↗')
    link.href=item.source;link.target='_blank';link.rel='noopener'
    const license=el('a',$('credit'),'CC BY 4.0')
    license.href=item.license;license.target='_blank';license.rel='noopener'
    el('span',$('credit'),'Credit the artist and note your changes if you share a remix.')
  }
  deck=new StreamDeck(item.audio,item.duration_s,$('volume').value/100,say)
  $('prepare').textContent='Isolate instruments'
  if(autoplay){
    deck.play()
    if(matchMedia('(max-width:850px)').matches)document.querySelector('.hero').scrollIntoView({block:'start'})
  }
  if(item.file){run('studio',token);return}
  try{
    const data=await json('/v1/session/'+item.id,{signal:controller.signal})
    if(token!==selection)return
    current=data.track
    if(data.report){deck.original=current.audio;attach(data.report)}
    else run('quick',token)
  }catch(e){if(token===selection)jobUI('Analysis unavailable. You can still play this song.')}
}
function load(file){
  if(!file)return
  if(file.size>128*1024**2)return say('Choose a recording smaller than 128 MB.')
  choose({id:'local-'+file.size,title:file.name,artist:'Local recording',audio:URL.createObjectURL(file),duration_s:0,file,analyze:'/v1/jobs'},false)
}
async function start(){
  try{
    ready=(await json('/v1/ready')).items
    if(filter==='featured')await browse()
    if(!selection&&ready.length)choose(ready[0],false)
    else if(!ready.length&&!selection){filter='all';browse()}
  }catch{say('The library is unavailable. Try opening a local file.')}
}
function gains(){
  if(aux)return {[aux]:1}
  return original?{Original:1}:Object.fromEntries(parts.map(k=>[k,solo?(k===solo?1:0):muted.has(k)?0:volumes[k]]))
}
function sync(){
  const levels=gains();deck.set(levels)
  const mutedNames=[...muted].map(k=>labels[k])
  $('kind').textContent=aux?labels[aux]+' ONLY':original?(parts.length?'IN THE STUDIO':'NOW PLAYING'):solo?labels[solo]+' ONLY':mutedNames.length===1?'WITHOUT '+mutedNames[0]:'YOUR MIX'
  $('karaoke').textContent=!original&&!solo&&muted.has('vocals.wav')?'Restore vocals':'Remove vocals'
  $('voice').textContent=solo==='vocals.wav'?'Full mix':'Just vocals'
  press($('karaoke'),!original&&!solo&&muted.has('vocals.wav'))
  press($('voice'),solo==='vocals.wav')
  document.querySelectorAll('.track').forEach((row,i)=>{
    const part=parts[i],buttons=row.querySelectorAll('button')
    press(buttons[0],muted.has(part));press(buttons[1],solo===part)
    row.classList.toggle('off',!original&&!levels[part])
    row.querySelector('input').value=volumes[part]*100
    row.querySelector('output').textContent=Math.round(volumes[part]*100)+'%'
  })
  if($('compare'))$('compare').textContent=original?'Hear my mix':'Hear original'
}
function reset(){
  volumes=Object.fromEntries(parts.map(k=>[k,1]))
  if(deck.loop){const t=deck.position();deck.loop=null;deck.seek(t)}
  aux=null;muted.clear();solo=null;original=true;deck.loop=null;taps=[];lastNote=null;sync()
}
function audition(part){
  aux=null
  if(solo===part)reset()
  else{original=false;solo=part;sync()}
  if(!deck.running)deck.play()
}
$('karaoke').onclick=()=>{
  const undo=!original&&!solo&&muted.has('vocals.wav')
  reset()
  if(!undo){original=false;muted.add('vocals.wav');sync()}
  if(!deck.running)deck.play()
}
$('voice').onclick=()=>audition('vocals.wav')
$('play').onclick=()=>deck.running?deck.pause():deck.play()
$('seek').oninput=()=>{deck.loop=null;deck.seek(+$('seek').value)}
$('loop').onclick=()=>{
  const t=deck.position()
  deck.loop=deck.loop?null:[Math.min(t,Math.max(0,deck.duration-1)),Math.min(t+4,deck.duration)]
  deck.seek(t)
}
function paint(){
  if(!r)return
  strip($('wave'),r.measurements.waveform.map(([a,b])=>Math.max(-a,b)),'#adf5cd',r.analysis.rhythm.beats_s,r.duration_s)

  document.querySelectorAll('.strip').forEach((c,i)=>strip(c,r.parts[parts[i]].peaks,colors[i]))
  if($('spectrum'))spectrum($('spectrum'),r.analysis.spectrum_db)
  if($('poster'))landscape($('poster'),r,deck.position())
}
const view=$('view')
function heading(title,body){
  const h=el('div',view,null,'heading'),copy=el('div',h)
  el('h2',copy,title);el('p',copy,body)
  return el('div',h,null,'row')
}
function mixer(){
  const row=heading('Mix the track','Solo a part to hear it alone, or mute it to see what disappears.')
  button(row,'Reset',reset)
  button(row,'Hear my mix',()=>{original=!original;sync();if(!deck.running)deck.play()}).id='compare'
  button(row,'Save mix ↓',()=>{
    try{
      const levels=gains()
      const url=deck.url(levels)
      if(!url)throw Error('Unmute a part before saving.')
      const link=document.createElement('a')
      link.href=url
      link.download='Moodify-mix.'+(levels.Original?r.format.toLowerCase():'wav')
      link.click()
    }
    catch(e){say(e.message)}
  },'primary')
  parts.forEach((part,i)=>{
    const line=el('div',view,null,'track')
    line.style.setProperty('--color',colors[i])
    el('b',line,labels[part])
    const wave=el('canvas',line,null,'strip')
    wave.onclick=e=>{deck.loop=null;deck.seek(deck.duration*e.offsetX/wave.clientWidth)}
    const slider=el('input',line)
    slider.type='range';slider.max=150;slider.setAttribute('aria-label',labels[part]+' level')
    slider.oninput=()=>{
      original=false;solo=null;muted.delete(part);volumes[part]=slider.value/100
      line.querySelector('output').textContent=slider.value+'%'
      clearTimeout(slider.timer)
      slider.timer=setTimeout(()=>{if(line.isConnected)sync()},100)
    }
    slider.onchange=()=>{clearTimeout(slider.timer);sync()}
    el('output',line)
    button(line,'Mute',()=>{original=false;solo=null;muted.has(part)?muted.delete(part):muted.add(part);sync()}).setAttribute('aria-label','Mute '+labels[part])
    button(line,'Solo',()=>audition(part)).setAttribute('aria-label','Solo '+labels[part])
  })
  if(r.specialist?.presence_scores){
    const info=el('details',view)
    el('summary',info,'What did Moodify hear?')
    for(const [name,score] of Object.entries(r.specialist.presence_scores))el('p',info,name+' · '+score.toFixed(2)+' signal')
    el('p',info,'Model scores are rough clues, not probabilities. Solo each part to check by ear.')
  }
  if(parts.includes('piano.wav'))el('p',view,'Parts are estimates. A quiet track may contain only spill from other instruments, especially piano.')
  sync()
}
function discover(){
  heading('Hidden in the mix','Each loop surrounds the loudest second of that estimated part. Switch to the full recording to hear it in context.')
  const grid=el('div',view,null,'grid')
  for(const moment of r.moments){
    const tile=el('article',grid,null,'tile')
    el('small',tile,time(moment.start_s)+' — '+time(moment.end_s))
    el('h3',tile,labels[moment.stem])
    const phrases={'vocals.wav':'Can you hear a breath between phrases?', 'drums.wav':'Follow the kick underneath the groove.', 'guitar.wav':'Listen for the edge of each plucked note.', 'bass.wav':'Hear the low notes carrying the rhythm.', 'piano.wav':'Can you pick out the keys?', 'other.wav':'What layers remain behind the lead?'}
    el('p',tile,phrases[moment.stem]||'Listen closely to this part.')
    const levels=r.parts[moment.stem].rms_dbfs.filter(v=>v>-60).sort((a,b)=>a-b)
    const lift=Math.round(moment.peak_dbfs-levels[Math.floor(levels.length/2)])
    el('p',tile,'At '+time(moment.peak_s)+(lift>0?' this part is '+lift+' dB above its typical audible level.':' this part reaches its loudest second.'))
    const mini=el('canvas',tile,null,'excerpt')
    const peaks=r.parts[moment.stem].peaks.slice(20*moment.start_s,Math.ceil(20*moment.end_s))
    strip(mini,peaks,colors[parts.indexOf(moment.stem)])
    const row=el('div',tile,null,'row')
    for(const full of [false,true])button(row,full?'In the mix':'Solo loop',()=>{
      aux=null;original=full;solo=full?null:moment.stem;sync()
      deck.loop=[moment.start_s,moment.end_s];deck.play(moment.start_s)
    })
  }
  if(!r.moments.length)el('p',grid,'No audible peaks found. Try a louder recording.')
  const row=el('div',view,null,'row')
  for(const k of ['harmonic.wav','percussive.wav'])button(row,k.startsWith('h')?'Hear sustained sounds':'Hear sharp attacks',()=>{
    reset();aux=k;sync();deck.play()
  })
  button(row,'Back to original',reset)
}
function beat(){
  const rhythm=r.analysis.rhythm
  const alternate=rhythm.detected
  const row=heading('Find the pulse',rhythm.bpm?'Tap with the music. A wider pulse marks the first beat of an estimated four-beat bar.':'No reliable beat grid. Tap steadily to measure your own tempo.')
  if(alternate){
    const source=el('p',view)
    const toggle=button(row,'',()=>{
      if(rhythm.beats_s===alternate.beats_s){
        rhythm.beats_s=current.tempo.alternate_beats_s
        rhythm.downbeats_s=rhythm.beats_s.filter((_,i)=>i%4===0)
        rhythm.bpm=current.tempo.publisher_bpm
      }else Object.assign(rhythm,alternate)
      taps=[];$('score').textContent='Tap to match the new pulse.'
      $('energy').dataset.time=''
      explain();describe();paint()
    })
    function explain(){
      const fast=rhythm.beats_s===alternate.beats_s
      toggle.textContent='Tap at '+Math.round(fast?current.tempo.publisher_bpm:alternate.bpm)+' BPM'
      source.textContent='The artist counts '+current.tempo.publisher_bpm+' beats a minute. Moodify heard twice as many. Try both and feel the difference.'
    }
    explain()
  }
  const tap=button(view,'Tap',()=>{
    if(!deck.running){deck.play();taps=[];return}
    const t=deck.position()
    if(t<=taps.at(-1)||t-taps.at(-1)>2)taps=[]
    taps.push(t);taps=taps.slice(-12)
    if(taps.length<2){$('score').textContent='Keep tapping…';return}
    const bpm=Math.round(60*(taps.length-1)/(t-taps[0]))
    const error=taps.reduce((sum,x)=>sum+Math.min(...rhythm.beats_s.map(y=>Math.abs(x-y))),0)/taps.length
    $('score').textContent=bpm+' BPM tapped'+(rhythm.beats_s.length?' · '+Math.round(error*1000)+' ms average distance to a beat':'')
  },'primary')
  tap.id='tap'
  el('p',view,'Tap once to start, then keep tapping or use the space bar.').id='score'
  const graph=el('canvas',view);graph.id='energy'
  el('p',view,'The line shows changes in loudness. Tall ticks are estimated downbeats. Click to seek.')
  graph.onclick=e=>{deck.loop=null;deck.seek(e.offsetX/graph.clientWidth*deck.duration)}
}
const notes=['C','C#','D','Eb','E','F','F#','G','Ab','A','Bb','B']
function tone(midi){
  ctx.resume()
  const osc=ctx.createOscillator(),amp=ctx.createGain(),t=ctx.currentTime
  osc.frequency.value=440*2**((midi-69)/12)
  amp.gain.setValueAtTime(.001,t);amp.gain.exponentialRampToValueAtTime(.11,t+.015)
  amp.gain.exponentialRampToValueAtTime(.001,t+.85)
  osc.connect(amp).connect(ctx.destination);osc.start(t);osc.stop(t+.9)
}
function keys(){
  const row=heading('Play along','The highlighted key is the strongest pitch in each second, folded into one octave. It may belong to the bass or another part.')
  button(row,'Hear estimated chord',()=>{
    const chord=r.analysis.segments[Math.floor(deck.position())]?.chord
    if(!chord){say('No clear chord here. Select another second.');return}
    const [root,mode]=chord.label.split(' ')
    for(const step of [0,mode==='minor'?3:4,7])tone(60+notes.indexOf(root)+step)
  })
  const board=el('div',view,null,'keyboard')
  let white=0
  notes.forEach((n,i)=>{
    const black=n.length>1
    const key=button(board,n,()=>tone(60+i),black?'black':'')
    if(black)key.style.left=(white*100/7)+'%'
    else white++
  })
  el('p',view).id='pitch'
  const timeline=el('div',view,null,'chords')
  for(const seg of r.analysis.segments)button(timeline,time(seg.start_s)+' · '+(seg.chord?.label||'Unclear'),()=>{
    deck.loop=null;deck.play(seg.start_s)
  })
  lastNote=null
}
function art(){
  const row=heading('Your sound print','The ridges trace the original spectrum. Bass lifts the hills, drums send sparks through them, and vocals bend the lines. Try muting a part in Mixer.')
  button(row,'Save artwork ↓',()=>{
    const c=$('poster'),g=c.getContext('2d')
    g.fillStyle='white';g.font='bold 30px sans-serif';g.fillText($('title').textContent,30,c.height-36,c.width-60)
    c.toBlob(blob=>save(blob,'Moodify.png'))
  },'primary')
  el('canvas',view).id='poster'
  const a=r.analysis,m=r.measurements
  const grid=el('div',view,null,'grid')
  for(const [name,value,copy] of [
    ['Balance',a.balance?a.balance.map(v=>Math.round(v*100)+'%').join(' / '):'Quiet','Bass, mids and highs below 8 kHz. More bass usually feels weightier.'],
    ['Brightness',a.centroid_hz?Math.round(a.centroid_hz)+' Hz':'Quiet','The centre of the sound spectrum. A higher value often sounds brighter.'],
    ['Dynamics',m.rms_dbfs_p95_minus_p05.toFixed(1)+' dB','The gap between quieter and louder moments. Overall loudness is '+(m.integrated_lufs==null?'unavailable':m.integrated_lufs.toFixed(1)+' LUFS')+'.']
  ]){
    const card=el('div',grid,null,'tile')
    el('small',card,name.toUpperCase());el('h3',card,value);el('p',card,copy)
  }
  el('canvas',view).id='spectrum'
  el('p',view,'Read left to right. Bass sits at the bottom, treble at the top. Brighter pixels indicate greater magnitude.')
}
function games(){
  heading('Trust your ears','Listen before you reveal the answer. These rounds use the parts of this recording.')
  const pool=r.moments.map(m=>m.stem)
  const options=el('div',view,null,'row'),box=el('div',view,null,'tile')
  function round(type){
    if(game){game.stop();game=null}
    reset();box.replaceChildren()
    const target=pool[Math.floor(Math.random()*pool.length)]
    const start=r.moments.find(m=>m.stem===target).start_s
    original=false;deck.loop=[start,Math.min(start+3,deck.duration)]
    if(type===0)solo=target;else muted.add(target)
    sync();deck.play(start)
    el('h3',box,type===0?'Which part is playing?':'Which part disappeared?')
    const answer=el('p',box,'Listen to the loop, then choose a part.')
    const choices=el('div',box,null,'row')
    for(const k of pool)button(choices,labels[k],()=>{
      answer.textContent=(k===target?'You got it! ':'It was '+labels[target]+'. ')+'Now hear the whole mix.'
      original=true;sync();choices.replaceChildren()
      button(choices,'Next round',()=>round(type),'primary')
    })
  }
  if(pool.length>1){
    button(options,'Guess the sound',()=>round(0))
    button(options,'Missing part',()=>round(1))
    button(options,'Rebuild the mix',()=>{
      stopGame();reset();original=false;pool.forEach(k=>muted.add(k));muted.delete(pool[0]);sync()
      deck.loop=[0,deck.duration];deck.play(0);box.replaceChildren()
      el('h3',box,'Build from '+labels[pool[0]].toLowerCase())
      const status=el('p',box,'Bring each part back in your own order.')
      const choices=el('div',box,null,'row')
      for(const k of pool.slice(1)){
        const add=button(choices,'＋ '+labels[k],()=>{
          muted.delete(k);sync();add.remove()
          if(!muted.size)status.textContent='All parts are playing. Compare with the original.'
        })
      }
      button(box,'Compare original',()=>{original=!original;sync()})
    })
    el('p',box,'Choose a challenge above to start playback.')
  }else el('p',box,'Try a song with more audible parts.')
  button(options,'Match the beat',()=>show(2))
  if(historyClips.length>=2)button(options,'Name that bass',()=>{
    if(game)game.stop()
    deck.pause();box.replaceChildren()
    const answer=historyClips[Math.floor(Math.random()*historyClips.length)]
    const clip=new Audio('/v1/files/'+answer.id+'/bass.wav')
    clip.currentTime=answer.start
    clip.ontimeupdate=()=>{if(clip.currentTime>=answer.start+3)clip.pause()}
    game={stop:()=>clip.pause()}
    clip.play().catch(()=>say('Could not play the bass clip.'))
    el('h3',box,'Which recording is this?')
    for(const clip of historyClips)button(box,clip.name,()=>{box.textContent=clip===answer?'Correct!':'It was '+answer.name})
  })
  else el('p',view,'Open a second song with bass to unlock Name that bass.')
}
const historyClips=[]
function show(i){
  if(game){game.stop();game=null}
  if(tab!==i){deck.loop=null;if(tab===5||tab===1)reset()}
  tab=i;view.replaceChildren()
  document.querySelectorAll('nav button').forEach((b,j)=>b.setAttribute('aria-current',i===j))
  $('ask').textContent=questions[i];$('yes').hidden=$('no').hidden=false
  ;[mixer,discover,beat,keys,art,games][i]()
  paint()
}
pages.forEach((name,i)=>button(document.querySelector('nav'),name,()=>show(i)))
function tick(now){
  requestAnimationFrame(tick)
  if(!deck||now-lastPaint<45)return
  lastPaint=now
  const t=deck.position(),sec=Math.floor(t)
  deck.checkLoop()
  $('duration').textContent=time(Math.round(deck.duration))
  $('seek').max=deck.duration
  document.body.classList.toggle('playing',deck.running)
  if($('play').textContent!==(deck.running?'Ⅱ':'▶'))$('play').textContent=deck.running?'Ⅱ':'▶'
  $('play').setAttribute('aria-label',deck.running?'Pause':'Play')
  $('clock').textContent=time(t);$('seek').value=t
  $('rail').style.setProperty('--played',t/Math.max(1,deck.duration)*100+'%');press($('loop'),deck.loop)
  if(!r)return
  const a=r.analysis
  if(deck.running&&!reduced.matches&&$('poster')){
    const index=Math.floor(t*20)
    const levels=gains()
    const amplitude=part=>(r.parts[part]?.peaks[index]||0)*(original?1:levels[part]||0)
    const energy={bass:amplitude('bass.wav')+amplitude('harmonic.wav')*(parts.length===2||aux?1:0),
      voice:amplitude('vocals.wav'),drum:amplitude('drums.wav')+amplitude('percussive.wav')*(parts.length===2||aux?1:0)}

    if($('poster'))landscape($('poster'),r,t,energy)
  }
  if(tab===2){
    const beats=a.rhythm.beats_s,down=a.rhythm.downbeats_s
    const bars=new Set(down)
    $('tap').classList.toggle('flash',!reduced.matches&&deck.running&&beats.some(x=>Math.abs(x-t)<.075))
    $('tap').style.transform=!reduced.matches&&deck.running&&down.some(x=>Math.abs(x-t)<.075)?'scale(1.08)':''
    const graph=$('energy')
    if(graph.dataset.time===String(t)&&graph.width===graph.clientWidth*2)return
    graph.dataset.time=String(t)
    const g=graph.getContext('2d'),w=graph.width=graph.clientWidth*2,h=graph.height=graph.clientHeight*2
    g.fillStyle='#534b71'
    for(const b of beats)g.fillRect(b/deck.duration*w,0,2,h*(bars.has(b) ? .55 : .2))
    g.strokeStyle='#aff6ce';g.lineWidth=3;g.beginPath()
    const samples=r.measurements.waveform
    for(let j=0;j<samples.length;j+=Math.max(1,Math.floor(samples.length/w))){
      g.lineTo(j/samples.length*w,h*(1-Math.min(1,Math.max(...samples[j].map(Math.abs)))))
    }
    g.stroke();g.fillStyle='white';g.fillRect(t/deck.duration*w,0,3,h)
  }
  if(tab===3&&sec!==lastNote){
    lastNote=sec
    const seg=a.segments[sec],midi=seg?.dominant_midi
    $('pitch').textContent=midi==null?'No clear pitch':notes[midi%12]+(Math.floor(midi/12)-1)+' · '+seg.dominant_pitch_hz+' Hz'
    document.querySelectorAll('.keyboard button').forEach((b,i)=>b.classList.toggle('lit',midi!=null&&midi%12===i))
    const row=document.querySelector('.chords')
    row.querySelector('[aria-current]')?.removeAttribute('aria-current')
    const selected=row.children[sec]
    if(selected){selected.setAttribute('aria-current','true');if(deck.running)row.scrollLeft=selected.offsetLeft-row.offsetLeft-80}
  }
}
requestAnimationFrame(tick)
for(const id of ['yes','no'])$(id).onclick=async()=>{
  try{
    await request('/v1/feedback',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({recording:r.id,topic:topics[tab],helpful:id==='yes',second:Math.min(600,deck.position())})})
    $('ask').textContent='Saved on this device. Thank you!';$('yes').hidden=$('no').hidden=true
  }catch(e){say(e.message)}
}
window.onresize=paint
window.onkeydown=e=>{
  if(e.key==='/'&&!e.target.matches('input')){e.preventDefault();$('search').focus();return}
  if(e.code!=='Space'||!deck||e.target.matches('button,input,a'))return
  e.preventDefault()
  if(!e.repeat)(tab===2?$('tap'):$('play')).click()
}
$('open').onclick=()=>$('file').click()
$('file').onchange=e=>{const f=e.target.files[0];load(f,f?.name);e.target.value=''}
window.ondragover=e=>e.preventDefault()
window.ondrop=e=>{e.preventDefault();const f=e.dataTransfer.files[0];load(f,f?.name)}
start()

window.addEventListener('pagehide',()=>{if(jobId)fetch('/v1/jobs/'+jobId,{method:'DELETE',keepalive:true}).catch(()=>{})})
