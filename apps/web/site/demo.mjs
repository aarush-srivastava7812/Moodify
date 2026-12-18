// Reference baseline. A closed vocabulary keeps the demo deterministic.
export const norm = s => s.normalize('NFKC').toLowerCase().replace(/[^\p{L}\p{N}]+/gu,' ').trim()
function fields(line) {
  const parts = []
  let cell='', quoted=false
  for(let i=0;i<line.length;i++){
    if(line[i]==='"'){
      if(quoted && line[i+1]==='"'){ cell+='"'; i++ }
      else quoted=!quoted
    }else if(!quoted && /[,\t]/.test(line[i])){ parts.push(cell.trim()); cell='' }
    else cell+=line[i]
  }
  if(quoted) throw Error('Check the quotation marks in your file. Use one song per line.')
  return [...parts,cell.trim()]
}
export function parseList(raw){
  const value=raw.trim()
  let rows
  if(value.startsWith('[')){
    rows=JSON.parse(value)
  }else{
    const lines=value.split(/\r?\n/).map(x=>x.trim()).filter(Boolean)
    const names=fields(lines[0]||'').map(norm)
    const title=names.findIndex(x=>['title','track name','song','name'].includes(x))
    const artist=names.findIndex(x=>['artist','artists','artist name','artist name s'].includes(x))
    if(title>=0) lines.shift()
    rows=lines.map(line=>{
      if(title<0 && /\s[-–—]\s/.test(line)){
        const [name,...credit]=line.split(/\s[-–—]\s/)
        return {title:name,artist:credit.join(' - ')}
      }
      const cells=fields(line)
      return title<0?{title:cells[0],artist:cells.slice(1).join(', ')}:{title:cells[title],artist:cells[artist]}
    })
  }
  if(!rows.length||rows.length>500)throw Error('Add between 1 and 500 songs.')
  return rows.map(row=>{
    const item=typeof row==='string'?{title:row}:row
    const title=item?.title??item?.name,artist=item?.artist??''
    if(typeof title!=='string'||!norm(title)||typeof artist!=='string'||title.length>300||artist.length>500)
      throw Error('Each song needs a title and an optional artist.')
    return {title:title.trim(),artist:artist.trim()}
  })
}
export function match(rows,catalog){
  const byTitle=new Map()
  for(const s of catalog){
    const key=norm(s.title)
    if(!byTitle.has(key))byTitle.set(key,[])
    byTitle.get(key).push(s)
  }
  const songs=new Set(), missing=[]
  for(const r of rows){
    const found=(byTitle.get(norm(r.title))||[]).filter(s=>!r.artist||norm(r.artist)===norm(s.artist)||s.artist.split(',').some(a=>norm(a)===norm(r.artist)))
    if(found.length===1)songs.add(found[0])
    else missing.push(r.title)
  }
  return {songs:[...songs],missing}
}
export function baseline(songs,query,catalog){
  const allowed=new Set(catalog.flatMap(s=>[...s.tags,...s.absent]))
  const banned=[], required=[], wanted=[], filters=[]
  let q=query.toLowerCase().replace(/\b(?:no|exclude|without)\s+(title|artist)\s+"([^"]+)"/g,(_,key,name)=>{
    if(!norm(name))throw Error('Enter a name between the quotes.')
    filters.push([key,norm(name)])
    return ' '
  })
  q=q.replace(/sukoon wale|sukoon|shaant/g,'calm').replace(/\budaas\b/g,'sad')
    .replace(/\bhindi gaane\b/g,'only hindi')
    .replace(/\b(?:joshile|upbeat)\b/g,'energetic').replace(/\b(\w+) nahi\b/g,'no $1')
    .replace(/(?:,\s*|\s+)(?:and |or |aur )?/g,' ').trim()
  let target=wanted
  for(const word of q.split(/\s+/).filter(Boolean)){
    if(['no','without','exclude','skip','avoid'].includes(word)){target=banned;continue}
    if(['only','sirf'].includes(word)){target=required;continue}
    if(['but','lekin'].includes(word)){target=wanted;continue}
    if(['and','songs','music','gaane','please','mujhe','chahiye','some','something'].includes(word))continue
    if(!allowed.has(word))throw Error('Unrecognized word “'+word+'”. See How it works for supported terms.')
    target.push(word)
  }
  if(!filters.length&&!banned.length&&!required.length&&!wanted.length||/\b(no|skip|avoid|exclude|without|only|sirf)$/.test(q))
    throw Error('Try a mood like “happy” or “calm and dreamy”.')
  return songs.filter(s=>!filters.some(([k,v])=>k==='title'?norm(s.title)===v:(' '+norm(s.artist)+' ').includes(' '+v+' ')))
    .filter(s=>banned.every(t=>s.absent.includes(t)&&!s.tags.includes(t))&&required.every(t=>s.tags.includes(t)))
    .map(s=>({...s,hits:wanted.filter(t=>s.tags.includes(t)).length}))
    .filter(s=>!wanted.length||s.hits).sort((a,b)=>b.hits-a.hits)
}
export function csv(rows){
  return ['Title,Artist',...rows.map(r=>[r.title,r.artist].map(s=>'"'+s.replace(/^[=+@-]/,"'$&").replaceAll('"','""')+'"').join(','))].join('\r\n')
}
