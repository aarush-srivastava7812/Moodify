const {chromium}=require('playwright-core'),fs=require('node:fs')
const cases=require('./complex.json')
if(!process.argv[2])throw Error('Provide an output JSON path')
;(async()=>{
 const b=await chromium.launch({channel:'chrome'})
 try{
 const p=await b.newPage({reducedMotion:'reduce'})
 p.setDefaultTimeout(105000)
 await p.goto('https://aarush-srivastava7812.github.io/moodify-web/site/?test='+Date.now())
 await p.click(process.argv[3]==='sample'?'#sample':'#library')
 const useAI=process.argv[3]!=='rules'
 if(useAI)await p.check('#ai',{timeout:70000})
 const rows=[]
 for(const {name,query} of cases){
   await p.fill('#mood',query)
   const response=p.waitForResponse(r=>r.url().endsWith('/api/rank')&&r.request().method()==='POST')
   const start=performance.now()
   await p.click('#mix')
   const res=await response
   const data=await res.json()
   await p.waitForSelector('#mix:enabled')
   const ms=Math.round(performance.now()-start)
   if(process.argv[3]!=='sample'&&!res.request().postDataJSON().library)throw Error('Wrong pool')
   if(res.request().postDataJSON().nvidia!==useAI)throw Error('Wrong inference mode')
   const row={name,ms,status:res.status(),count:data.results?.length||0,top:data.results?.slice(0,3).map(s=>s.title)||[],artists:data.results?.slice(0,3).map(s=>s.artist)||[],pool:data.identified,detail:data.detail,provider:data.provider,notes:data.notes}
   console.log(name,ms,row.status,row.count,row.provider)
   rows.push(row)
   fs.writeFileSync(process.argv[2],JSON.stringify(rows,null,2)+'\n')
 }
 }finally{await b.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
