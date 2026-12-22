const {chromium}=require('playwright-core')
const assert=require('node:assert/strict')
;(async()=>{
 const browser=await chromium.launch({channel:'chrome',headless:true,args:['--mute-audio']})
 try{
  const p=await browser.newPage({viewport:{width:1280,height:900}})
  p.on('response',res=>{if(res.status()>=400)console.log(res.status(),res.url())})
  p.on('response',r=>{if(r.url().includes('.mp3')||r.url().endsWith('/jobs?mode=quick'))console.log(r.status(),r.url())})
  p.on('pageerror',e=>console.log(e.message))
  p.on('requestfailed',req=>{if(!req.failure().errorText.includes('ABORTED'))console.log(req.url(),req.failure())})
  await p.goto('http://127.0.0.1:8011/')
  await p.waitForSelector('.track')
  await p.locator('#search').fill(process.argv[2]||'Cipher')
  const button=p.getByRole('button',{name:'Play '+(process.argv[2]||'Cipher')+' by Kevin MacLeod',exact:true})
  await button.click()
  await p.waitForFunction(()=>document.querySelector('#seek').value>0.1,null,{timeout:60000})
  console.log('Playing from',await p.locator('#title').innerText())
  await p.waitForSelector('#studio:visible',{timeout:60000})
  console.log('Playing',await p.locator('#title').innerText(),await p.locator('#duration').innerText(),await p.locator('#notice').innerText())
  if(process.argv[2]==='Sneaky Snitch'){
   for(const tempo of [174,87]){
    await p.getByRole('button',{name:'Tap at '+tempo+' BPM'}).click({timeout:5000})
    assert.ok((await p.locator('body').innerText()).includes(tempo+' BPM'))
   }
   console.log('Pulse switching passed')
  }
  await p.screenshot({path:'.cache/quick.png'})
  await p.locator('#prepare').click()
  await p.locator('#cancel').click()
  await p.waitForSelector('#prepare:visible')
  console.log('Cancellation passed')
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})


