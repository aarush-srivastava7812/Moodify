import {readFileSync,writeFileSync} from 'node:fs'
const read=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8'))
const titles=read('../site/catalog.json').map(s=>s.title)
const api=process.argv[2]||'http://127.0.0.1:8765'
const cases=read('complex.json')
cases.push(...['Energetic and uplifting','Calm, no rap','Sukoon wale Hindi gaane','Happy, no artist "Coldplay"','Calm, no title "Yellow"'].map(query=>({name:query,query})))
const report=[]
for(let round=0;round<6;round++){
  for(const [i,{name,query}] of cases.entries()){
    const start=performance.now()
    const res=await fetch(api+'/api/rank',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({titles,query})})
    const data=await res.json()
    const ms=performance.now()-start
    if(![200,422].includes(res.status))throw Error(res.status)
    const status=res.ok?(data.results.length?(data.approximate?'Partial':'Ranked'):'Empty'):'Clarify'
    if(!round)report.push({name,status,count:data.results?.length||0,top:data.results?.slice(0,3).map(s=>s.title)||[],samples:[]})
    else{
      if(status!==report[i].status)throw Error('Inconsistent status')
      report[i].samples.push(+ms.toFixed(3))
    }
  }
}
for(const r of report){
  r.median=+r.samples.slice().sort((a,b)=>a-b)[2].toFixed(2)
  console.log(r.name,r.status,r.count,r.median,r.top)
}
writeFileSync(new URL('../site/replay.json',import.meta.url),JSON.stringify({...read('../site/replay.json'),api:api.startsWith('http://127.')?'Local HTTP':'Hosted HTTP',report:report.slice(0,10),controls:report.slice(10)},null,2)+'\n')
