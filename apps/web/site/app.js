import {parseList,match,baseline,csv} from './demo.mjs'
const $=s=>document.querySelector(s)
const el=(tag,value)=>{const node=document.createElement(tag);node.textContent=value;return node}
const api=document.body.dataset.engine==='service'?'./api/rank':(location.hostname==='aarush-srivastava7812.github.io'?'https://moodify-rank-7812.onrender.com/api/rank':'')
const remote=Boolean(api)
let catalog=[], source='sample', output=[], revision=0
function msg(t){
  $('#status').textContent=t
  if(t.startsWith('Unrecognized word')||t==='Try simpler terms from How it works.'){
    $('#status').textContent='This demo understands short mood tags and filters. Try “calm and dreamy” or “energetic, no rap”. Your original text is still in the box. '
    const guide=el('button','See supported tags')
    guide.type='button'
    guide.onclick=()=>$('#help').click()
    $('#status').append(guide)
  }
}
const chips=[...document.querySelectorAll('[data-q]')]
function reset(){
  revision++
  stopReveal()
  $('#orbit').replaceChildren()
  $('#results').hidden=true
  $('#mix').disabled=!catalog.length
  msg('')
  for(const button of chips)button.setAttribute('aria-pressed',$('#mood').value.includes(button.dataset.q))
}
let librarySize=0
function select(id){
  const custom=id==='paste'||id==='upload'
  source=id
  for(const button of document.querySelectorAll('.tabs button'))button.setAttribute('aria-pressed',button.id===id)
  $('#view').hidden=id!=='sample'
  $('#songs').hidden=!custom
  $('#note').textContent=id==='library'?librarySize.toLocaleString('en-US')+' tracks · Up to 20 picks':custom?'Up to 500 entries. Include artists to resolve duplicate titles.':''
  reset()
  if(custom)$('#songs').focus()
}
$('#library').onclick=()=>select('library')
$('#sample').onclick=()=>select('sample')
$('#paste').onclick=()=>select('paste')
$('#upload').onclick=()=>$('#file').click()
$('#file').onchange=async e=>{
  const file=e.target.files[0]
  if(!file)return
  e.target.value=''
  reset()
  try{
    if(file.size>500000) throw Error('Files must be under 500 KB.')
    const data=await file.text()
    parseList(data)
    $('#songs').value=data
    select('upload')
    $('#note').textContent=file.name+' · Only catalog titles can match.'
  }catch(err){msg(err.message)}
}
$('#mixer').oninput=reset
function setMood(value){
  $('#mood').value=value
  reset()
  $('#mood').focus()
}
const decks=[
 ['Highlights',...chips.map(b=>[b.innerText,b.dataset.q,b.querySelector('img').getAttribute('src')])],
 ['Motion',['Night drive','Adrenaline and groovy',51],['Dance floor','Party and fast',0],['Full throttle','Fast and energetic',46],['Big screen','Cinematic and uplifting',35]],
 ['Focus',['Deep work','Focused and calm',24],['Piano room','Piano and instrumental',8],['No words','Only instrumental',38],['Daydream','Dreamy and slow',1]],
 ['Feelings',['Bittersweet','Melancholic and romantic',17],['Old friends','Nostalgic and happy',15],['Rainy day','Sad and slow',55],['Fresh start','Uplifting and happy',36]],
 ['Sound',['Indie hour','Indie and dreamy',4],['Rock out','Rock and energetic',39],['Club lights','Electronic and edm',51],['Pop hits','Pop and happy',52]],
 ['Desi',['Sukoon','Sukoon wale Hindi gaane',24],['Josh','Joshile Hindi gaane',0],['Filmy','Bollywood and romantic',17],['Yaadein','Nostalgic Hindi gaane',58]]
]
function animateIn(elements){
 if(!reduce.matches)Array.from(elements).forEach((node,i)=>node.animate([{opacity:0,transform:'translateY(18px) scale(.96)'},{opacity:1,transform:'none'}],{duration:440,delay:i*55,easing:'cubic-bezier(.18,.78,.21,1)',fill:'backwards'}))
}
for(const [label,...cards] of decks){
 const tab=el('button',label)
 tab.type='button'
 tab.setAttribute('aria-pressed',label==='Highlights')
 $('.shelves').append(tab)
 tab.onclick=()=>{
   for(const t of $('.shelves').children)t.setAttribute('aria-pressed',t===tab)
   cards.forEach(([name,q,img],i)=>{
     const b=chips[i]
     b.dataset.q=q
     b.querySelector('span').textContent=name
     b.querySelector('img').src=typeof img==='number'?'art/'+img+'.jpg':img
     b.setAttribute('aria-pressed',$('#mood').value.includes(q))
   })
   animateIn(chips)
 }
}
$('.chrome').onclick=()=>{if(!reduce.matches)setTimeout(()=>animateIn([...chips,$('.composer')]),250)}
$('#blend').onclick=e=>e.currentTarget.setAttribute('aria-pressed',e.currentTarget.getAttribute('aria-pressed')!=='true')
for(const button of chips)button.onclick=()=>{
 const q=button.dataset.q
 const mood=$('#mood').value.trim()
 if(!mood||$('#blend').getAttribute('aria-pressed')!=='true')return setMood(q)
 const [base,...rules]=mood.split(/, (?=no )/i)
 const parts=base.split(' + ')
 setMood([parts.includes(q)?parts.filter(p=>p!==q).join(' + '):[...parts,q].join(' + '),...rules].filter(Boolean).join(', '))
}
function choices(title,entries,append=false){
 show(title,entries.map(([name,value])=>{
  const b=el('button',name+'   ·   '+value)
  b.className='idea'
  b.onclick=()=>{
    $('dialog').close()
    const prev=$('#mood').value.trim()
    setMood(append&&prev?prev+', '+value:value)
  }
  return b
 }))
}
$('#excludeMenu').onclick=()=>choices('Leave out…',[['Genre','no rap'],['Vocals','no instrumental'],['Artist','no artist "Coldplay"'],['Title','no title "Yellow"'],['Genre','no edm'],['Mood','no sad']],true)
$('#ideas').onclick=()=>choices('Start with a prompt',[
 ['Night run','Fast and groovy, no rap'],['Film score','Cinematic and dreamy, only instrumental'],['Hinglish','Sukoon wale Hindi gaane'],['Throwback','Nostalgic and happy, no artist "Coldplay"'],['Late night','Calm and dreamy, no title "Yellow"'],['Two rules','Energetic and pop, no rap, no instrumental']])

$('#surprise').onclick=()=>{
  const options=['Fast and happy','Dreamy and romantic','Energetic, no rap','Calm and nostalgic','Sukoon wale Hindi gaane','Uplifting and happy','Sad and slow'].filter(q=>q!==$('#mood').value)
  setMood(options[Math.floor(Math.random()*options.length)])
}
$('#edit').onclick=()=>{
  $('#mood').focus()
  $('#mood').select()
}
function show(title,items){
  $('#dialogTitle').textContent=title
  $('#info').replaceChildren(...items)
  $('dialog').showModal()
  $('dialog').scrollTop=0
}
$('#help').onclick=()=>show('How it works',[
  el('h3','1. Choose a list'),
  el('p','Open Across the dial to explore the '+catalog.length+' sample tracks. Paste one Title - Artist per line or upload TXT, CSV (title,artist) or a JSON array of titles or objects. Up to 500 rows and 500 KB.'),
  el('h3','2. Pick a mood'),
  el('p','Try “happy and romantic” or “sukoon wale Hindi gaane”. This demo matches simple tags. Catalog mode estimates moods from numeric audio features and returns up to 20 songs. Put exclusions last, like energetic, no rap or calm, no artist "Coldplay". Exclude a song with no title "Yellow".'),
  el('p','Tags: '+[...new Set(catalog.flatMap(s=>s.tags))].sort().join(', ')),
  el('h3','3. Take your mix'),
  el('p','Export your mix as a CSV. Unknown tracks and songs with unverified restrictions stay out of your mix.'),
  el('p',remote?'Titles, artists and your mood go to Render. With NVIDIA selected, mood text also goes to NVIDIA.':'Your list and mood stay in this browser.')
])
function track(s,showTags=false){
  const row=el('li',''), art=el('img',''), copy=el('div','')
  art.className='art'
  art.alt=''
  art.loading='lazy'
  art.src=s.cover
  copy.className='track'
  const title=el('strong',s.title)
  copy.append(title,el('span',s.artist+(s.bpm?' · '+s.bpm+' BPM':'')))
  row.append(art,copy)
  if(showTags){
    row.tabIndex=-1
    const tags=el('span',s.tags.filter(t=>!['sung','english','hindi'].includes(t)).slice(0,3).join(' · '))
    tags.className='tags'
    row.append(tags)
  }
  return row
}
$('#view').onclick=()=>{
  const search=el('input',''), list=el('ul',''), count=el('p','')
  list.className='catalog'
  list.tabIndex=0
  list.setAttribute('aria-label','Songs')
  search.type='search'
  search.onkeydown=e=>{
    if(e.key==='Escape'){
      e.preventDefault()
      $('dialog').close()
    }
  }
  search.placeholder='Search by song, artist or tag'
  search.setAttribute('aria-label',search.placeholder)
  count.setAttribute('role','status')
  search.oninput=()=>{
    list.scrollTop=0
    const rows=catalog.filter(s=>[s.title,s.artist,...s.tags].join(' ').toLowerCase().includes(search.value.trim().toLowerCase()))
    count.textContent=rows.length?rows.length+' of '+catalog.length+' tracks':'Nothing found. Try another title or tag.'
    list.replaceChildren(...rows.map(s=>track(s)))
  }
  search.oninput()
  show('Across the dial',[search,count,list])
  search.focus({preventScroll:true})
}
$('#close').onclick=()=>$('dialog').close()
$('#save').onclick=()=>{
  const a=el('a','')
  a.download='moodify.csv'
  a.href=URL.createObjectURL(new Blob([csv(output)],{type:'text/csv'}))
  a.click()
  setTimeout(()=>URL.revokeObjectURL(a.href),1000)
}
const reduce=matchMedia('(prefers-reduced-motion: reduce)')
function stopReveal(){
  for(const animation of $('#results').getAnimations({subtree:true}))animation.cancel()
}
reduce.addEventListener('change',()=>{if(reduce.matches)stopReveal()})
function revealMix(){
  const stage=$('.stage'), orbit=$('#orbit'), rows=[...$('ol').children]
  const count=Math.min(8,output.length)
  stage.hidden=!count
  $('#total').textContent=output.length+(output.length===1?' track':' tracks')
  const heading=count?$('#heading'):$('#edit')
  heading.focus({preventScroll:true})
  $('#results').scrollIntoView({block:'start'})
  if(!count)return
  // Only animate matching songs. Final positions use percentages so rotation
  // and resizing never leave covers stranded at old pixel coordinates.
  for(const [i,song] of output.slice(0,count).entries()){
    const card=el('button',''), photo=el('img','')
    const side=i%2?-1:1, slot=Math.floor(i/2)
    const dx=[.26,.37,.41,.29][slot]*side
    const dy=[-.27,-.12,.20,.30][slot]*side
    const tilt=side*[-13,8,-7,16][slot]
    card.style.cssText='left:'+(50+100*dx)+'%;top:'+(50+100*dy)+'%;--tilt:'+tilt+'deg'
    photo.src=song.cover
    photo.alt=''
    card.append(photo)
    card.title=song.title
    card.setAttribute('aria-label','Jump to '+song.title)
    card.onclick=()=>{
      const row=rows[i]
      row.focus({preventScroll:true})
      row.scrollIntoView({behavior:reduce.matches?'instant':'smooth',block:'center'})
      if(!reduce.matches)row.animate([{background:'#ffdfac'},{background:'transparent'}],{duration:1200})
    }
    orbit.append(card)
    if(reduce.matches)continue
    const frames=[]
    for(let k=0;k<=36;k++){
      const p=k/36, a=(p-1)*2.45
      const x=(dx*Math.cos(a)-dy*Math.sin(a))*(.16+.84*p)
      const y=(dy*Math.cos(a)+dx*Math.sin(a))*(.16+.84*p)
      const angle=tilt+(p-1)*95
      frames.push({transform:'translate(-50%,-50%) translate('+((x-dx)*orbit.clientWidth)+'px,'+((y-dy)*orbit.clientHeight)+'px) rotate('+angle+'deg) scale('+(.2+.8*p)+')',opacity:Math.min(1,p*4)})
    }
    card.animate(frames,{duration:960,delay:i*38,fill:'backwards',easing:'cubic-bezier(.22,.72,.22,1)'})
  }
  if(reduce.matches)return
  $('.mixTitle').animate([{opacity:0,transform:'translateY(12px) scale(.8)'},{opacity:1,transform:'none'}],{duration:540,delay:200,easing:'ease-out',fill:'backwards'})
  rows.slice(0,9).forEach((row,i)=>row.animate([{opacity:0,transform:'translateY(16px)'},{opacity:1,transform:'none'}],{duration:340,delay:140+42*i,fill:'backwards',easing:'ease-out'}))
}
$('#mixer').onsubmit=async e=>{
  e.preventDefault()
  reset()
  const id=revision
  $('#mix').disabled=true
  msg('Checking your list…')
  try{
    const useLibrary=librarySize>0&&source!=='sample'
    const rows=source==='sample'?catalog:source==='library'?[]:parseList($('#songs').value)
    let {songs,missing}=match(rows,catalog)
    let identified=songs.length
    const query=$('#mood').value.trim().replaceAll(' + ',' and ')
    if(!query)throw Error('Describe your mood first.')
    let explanation=''
    const started=performance.now()
    if(remote){
      msg($('#ai').checked?'Interpreting your mood with NVIDIA…':'Ranking '+(source==='library'?librarySize:rows.length)+' tracks with the private engine…')
      const res=await fetch(api,{method:'POST',headers:{'Content-Type':'application/json'},
        body:JSON.stringify({library:useLibrary,entries:useLibrary&&source!=='library'?rows:null,titles:useLibrary?[]:songs.map(s=>s.title),query,nvidia:$('#ai').checked}),signal:AbortSignal.timeout(100000)})
      const body=await res.json().catch(()=>{throw Error('The service is waking up. Try again shortly.')})
      if(!res.ok)throw Error(typeof body.detail==='string'?body.detail:'Check the mood and try again.')
      if(id!==revision)return
      if(useLibrary){missing=body.missing;identified=body.identified}
      output=body.results
      explanation=(body.approximate?' Approximate match using '+body.preferences.join(', ')+'.':'')+' '+Math.round(performance.now()-started)+' ms round trip. '+(body.notes||[]).join(' ')
    }else output=baseline(songs,query,catalog)
    msg('')
    $('#summary').textContent=(source==='library'?'Catalog of '+identified.toLocaleString('en-US')+' recordings. ':identified+' unique songs identified from '+rows.length+' entries. ')+output.length+' match your request.'+(!output.length?' Try a broader mood or check your filters.':'')+explanation
    $('#save').hidden=!output.length
    $('ol').replaceChildren(...output.map(s=>track(s,true)))
    $('#missing').hidden=!missing.length
    $('#missing summary').textContent=missing.length+' unmatched entries'
    $('#missing ul').replaceChildren(...missing.map(t=>el('li',t)))
    $('#results').hidden=false
    revealMix()
  }catch(err){
    if(id===revision){
      msg(err.name==='TimeoutError'||err.name==='TypeError'?'Could not reach the ranking service. Try again shortly.':err.message)
      $('#status').scrollIntoView({block:'nearest'})
    }
  }
  finally{if(id===revision)$('#mix').disabled=false}
}
try{
  catalog=await (await fetch('./catalog.json')).json()
  $('#count').textContent=catalog.length+' tracks · Hindi & English'
  $('#view').disabled=false
  $('#engine').textContent=remote?'Private engine · Song entries and your prompt go to Render':'Browser matcher · 65 supported songs · Runs on this device'
  if(remote)fetch(api.replace('/api/rank','/health'),{cache:'no-store'}).then(res=>res.json()).then(data=>{
    if(data.library){
      librarySize=data.library.total
      $('#library').hidden=false
      $('.tabs').classList.add('expanded')
      $('#headlineCount').textContent=librarySize.toLocaleString('en-US')+' tracks · '+data.library.hindi+' Hindi'
      $('#mode').textContent='Private engine · Estimated moods'
      if(source==='sample'&&!$('#mood').value&&!$('dialog').open&&revision===1)select('library')
    }
    $('#aiOption').hidden=!data.nvidia
  }).catch(()=>{})
  $('#mode').textContent=remote?'Private service · Sample catalog':'Your list stays in this browser'
  reset()
}catch{msg('Could not load the catalog. Refresh to retry.')}

// The back half of the ellipse passes behind the LP. Small screens use fewer
// covers, keeping the same loop speed without crowding the record.
function studio(){
  const stage=$('.carousel'), panel=$('.panel')
  const tiles=[35,1,8,46,55,17,0,15,38,58,39,51,4,36,24,52].map((index,i)=>{
    const tile=el('img','')
    tile.alt=''
    tile.src=i===0?'summit.jpg':catalog[index].cover
    tile.decoding='async'
    return tile
  })
  $('.stream').append(...tiles)
  let phase=.18, previous=0, frame=0, active=true, paused=reduce.matches
  let width,height
  function paint(){
    const n=width<570?9:width<850?12:tiles.length
    for(let i=0;i<tiles.length;i++){
      const tile=tiles[i]
      if(i>=n){tile.hidden=true;continue}
      tile.hidden=false
      const t=phase+2*Math.PI*i/n, z=Math.sin(t), x=Math.cos(t)
      const size=.79+.26*z
      tile.style.transform='translate(-50%,-50%) translate3d('+x*width*.435+'px,'+(z*height*.326-x*height*.06)+'px,0) perspective(450px) rotateY('+(-x*47)+'deg) rotateZ('+(x*8)+'deg) scale('+size+')'
      tile.style.zIndex=String(101+Math.round(90*z))
    }
    $('.disc').style.transform='rotate('+phase*170+'deg)'
  }
  function spin(now){
    if(previous)phase+=Math.min(now-previous,60)*Math.PI/19000
    previous=now
    paint()
    frame=requestAnimationFrame(spin)
  }
  function sync(){
    cancelAnimationFrame(frame)
    previous=0
    if(active&&!paused&&!document.hidden)frame=requestAnimationFrame(spin)
  }
  function resize(){
    width=stage.clientWidth
    height=stage.clientHeight
    paint()
  }
  resize()
  new ResizeObserver(resize).observe(stage)
  new IntersectionObserver(([entry])=>{active=entry.isIntersecting;sync()}).observe(stage)
  document.addEventListener('visibilitychange',sync)
  function tilt(){
    const visible=(innerHeight-$('#benchmarks').getBoundingClientRect().top)/Math.min(innerHeight*.86,560)
    const remaining=reduce.matches||paused?0:1-Math.max(0,Math.min(1,visible))
    panel.style.transform='perspective(1100px) rotateX('+remaining*20+'deg) scale('+(1-.09*remaining)+')'
  }

  reduce.addEventListener('change',()=>{paused=reduce.matches;sync();tilt()})
  addEventListener('scroll',tilt,{passive:true})
  addEventListener('resize',tilt)
  tilt()
  sync()
}

$('#examples').onclick=()=>setMood('Calm, no rap')
const sections=[...document.querySelectorAll('.labnav button')]
for(const button of sections)button.onclick=()=>{
  for(const item of sections){
    const selected=button===item
    item.setAttribute('aria-pressed',selected)
    const section=document.getElementById(item.getAttribute('aria-controls'))
    section.hidden=!selected
    if(selected)animateIn(section.children)
  }
}
function lab(){
  const queries=document.querySelectorAll('#queries button')
  for(const button of queries)button.onclick=()=>{
    for(const item of queries)item.setAttribute('aria-pressed',item===button)
    const songs=baseline(catalog,button.textContent,catalog)
    const cover=el('img','')
    cover.alt=''
    cover.src=songs[0].cover
    $('#flow').replaceChildren(el('span',catalog.length+' tracks'),el('span','→'),el('span',songs.length+' matches'),el('span','→'),cover,el('span','1. '+songs[0].title))
    animateIn($('#flow').children)
  }
  queries[0].click()
  const count=tag=>catalog.filter(s=>s.tags.includes(tag)).length
  $('#size').textContent='100,771'

  for(const i of [0,28,36,17,24,8]){
    const art=el('img','')
    art.alt=''
    art.src=catalog[i].cover
    $('#collage').append(art)
  }
  const parts=['hindi','english','instrumental']
  const ring=$('.donut')
  let offset=0
  for(const [i,key] of parts.entries()){
    const n=count(key)
    const line=el('div',key+' ')
    line.append(el('span',n))
    $('#languages').append(line)
    offset+=100*n/catalog.length
    ring.style.setProperty('--end'+i,offset+'%')
  }
  const moods=['energetic','romantic','calm','happy','dreamy','sad']
  const peak=Math.max(...moods.map(count))
  function bar(selector,name,value,fraction){
    const line=el('div','')
    const fill=el('span','')
    fill.style.setProperty('--fill',fraction*100+'%')
    line.append(el('span',name),fill,el('span',value))
    $(selector).append(line)
  }
  for(const key of moods)bar('#moods',key,count(key),count(key)/peak)
  // Published Experiment 02 snapshot. Leave listener metrics null until judged.
  const snapshot={times:[['65 · median',.320],['500 · median',1.225],['500 · p95',2.359]],complex:'0 / 10',rules:'4 / 4',precision:null,ndcg:null}
  for(const [label,value] of snapshot.times)bar('#times',label,value.toFixed(3),value/Math.max(...snapshot.times.map(row=>row[1])))
  for(const key of ['complex','rules','precision','ndcg']){
    const field=document.getElementById(key)
    field.textContent=snapshot[key]??'Awaiting ratings'
    if(key==='complex'||key==='rules'){
      const [passed,total]=snapshot[key].split('/').map(Number)
      const segments=el('div','')
      segments.className='segments'
      segments.setAttribute('aria-hidden','true')
      for(let i=0;i<total;i++){
        const segment=el('span','')
        if(i<passed)segment.className='passed'
        segments.append(segment)
      }
      field.after(segments)
    }
    field.classList.toggle('pending',snapshot[key]==null)
  }
}
if(catalog.length){studio();lab()}

for(const [label,copy] of [
 ['01   Identify','The research importer resolves playlist IDs and checks cached track features before looking up missing IDs through ReccoBeats.'],
 ['02   Listen','Audio experiments estimate tempo, loudness, vocals and mood from available audio. The sample uses editorial tags. Catalog mood estimates combine tempo, energy, acousticness and other audio features.'],
 ['03   Interpret','English and Hinglish rules turn requests into preferences and restrictions. When available, optional NVIDIA parsing sends your mood text to NVIDIA.'],
 ['04   Filter','The private ranker checks required and excluded tags before scoring. Missing evidence can disqualify a song. Release years need dated records.'],
 ['05   Rank','Catalog mode ranks eligible songs using 13 audio profiles, genre and tempo. Linked recordings also get model scores. The browser matcher counts matching tags instead.']
]){
 const step=el('button',label)
 $('.stages').append(step)
 step.onclick=()=>{
  for(const b of $('.stages').children)b.setAttribute('aria-pressed',b===step)
  $('#researchText').textContent=copy
  animateIn([$('#researchText')])
 }
}
$('.stages button').click()
try{
 const {libraryRun}=await (await fetch('./replay.json?v=p0bench3')).json()
 const {after,repeat,rules,checks}=libraryRun
 const seconds=ms=>(ms/1000).toFixed(2)+' s'
 function median(rows){
   const sorted=rows.map(r=>r.ms).sort((a,b)=>a-b)
   const i=Math.floor(sorted.length/2)
   return seconds(sorted.length%2?sorted[i]:(sorted[i-1]+sorted[i])/2)
 }
 const ranked=after.filter(r=>r.count>0).length
 $('#verdict').textContent='Catalog · '+ranked+' of 10 returned songs with NVIDIA selected. Median '+median(after)+' across all outcomes. Rules only '+median(rules)+'. Repeat '+median(repeat)+'. Nonempty mixes took '+median(after.filter(r=>r.count))+' at the median. One NVIDIA error recovered on repeat. Four requests require evidence the models cannot provide. These stop before inference.'
 const examples=el('div','')
 examples.className='controls'
 examples.append(el('h3','Live API · Median of five requests without NVIDIA'))
 for(const r of checks){
   examples.append(el('p',(r.identified===500?'500 distinct playlist entries':'Hindi catalog search')+' · '+r.count+' picks · '+r.median+' ms'))
 }
 $('.replay').append(examples)
 const peak=Math.max(...after.map(r=>r.ms))
 for(const [i,r] of after.entries()){
   const row=el('div','')
   row.style.setProperty('--ms',100*r.ms/peak+'%')
   const status=r.count?r.count+' songs':r.status===422?'Clarify':r.status===200?'Empty':'Error'
   row.append(el('span',String(i+1).padStart(2,'0')+'   '+r.name),el('span',status),el('span',seconds(r.ms)))
   row.append(el('small','Rules '+seconds(rules[i].ms)+' · Repeat '+seconds(repeat[i].ms)))
   row.append(el('small',r.top.join(' · ')||(r.detail||'No eligible tracks')+ (repeat[i].count ? ' Repeat · '+repeat[i].top.join(' · ') : '')))
   if(r.notes?.length)row.append(el('small',r.notes.join(' ')))
   $('#runs').append(row)
 }
}catch{$('#verdict').textContent='Benchmark data unavailable.'}
