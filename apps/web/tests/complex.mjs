import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {baseline} from '../site/demo.mjs'
const load=path=>JSON.parse(readFileSync(new URL(path,import.meta.url)))
const catalog=load('../site/catalog.json')
const cases=load('./complex.json')
assert.equal(cases.length,10)
for(const {name,query} of cases){
  assert.ok(query.length<=1000)
  try{
    const result=baseline(catalog,query,catalog)
    console.log(name,'REVIEW',result.length,'tracks returned. Verify the constraints before changing the baseline.')
    process.exitCode=1
  }catch(error){
    if(!error.message.startsWith('Unrecognized word'))throw error
    console.log(name,'CLARIFY',error.message.split('.')[0])
  }
}
