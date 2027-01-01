// Offline synthetic grid. Each price has one stale sibling. Chromium computes
// the reference with actual timers. No network or external scripts.
const { chromium }=require(process.env.PW || 'playwright-core')
const { spawnSync }=require('node:child_process')
const assert=require('node:assert/strict')
const styles=[
 ['hidden','<i hidden>$98</i>'],['inline','<s style="display:none">$97</s>'],
 ['css','<style>.retired{display:none}</style><i class="retired">$96</i>'],
 ['inherited','<span style="visibility:hidden"><s>$95</s></span>'],
 ['details','<details><summary></summary>$94</details>'],
 ['template','<template><b>$93</b></template>'],
 ['attribute','<style>[data-old="yes"]{display:none!important}</style><b data-old=yes>$92</b>'],
 ['media','<style>@media (min-width: 700px){.gone{display:none}}</style><i class=gone>$91</i>'],
 ['contents','<span style="display:contents"><i hidden>$90</i></span>'],
 ['nested','<style>.stock > .old {display:none}</style><span class="stock"><s class="old">$89</s></span>']
]
const docs=[]
for(const [kind,old] of styles)for(const delay of [-1,0,18,90,155,200,275,320,450,900]){
 const id='p'+docs.length, price=['$5.98','£3.50','19,99 €','¥420','₹199'][docs.length%5]
 const html='<section id="s'+id+'">'+old+'<b id="'+id+'"'+(delay<0?' class="ready"':'')+'>'+(delay<0? price:'Loading')+'</b></section>'+
  (delay<0?'':'<script>setTimeout(()=>{document.getElementById("'+id+'").textContent='+JSON.stringify(price)+';document.getElementById("'+id+'").className="ready"},'+delay+')</script>')
 docs.push({kind,delay,price,html,selector:'#s'+id})
}
async function main(){
 const browser=await chromium.launch({headless:true})
 const page=await browser.newPage({viewport:{width:1280,height:720},offline:true})
 try {
  await page.setContent(docs.map(d=>d.html).join('\n'))
  await page.waitForFunction(()=>!document.body.innerText.includes('Loading'),null,{timeout:5000})
  for(const d of docs)assert.equal((await page.locator(d.selector).innerText()).trim(),d.price)
 }finally{await browser.close()}
 const results={}
 for(const role of ['PUB','BASE','CB','WAIT','PUB_TARGETED','CB_TARGETED']){
  // Keep targeted reads separate. They require knowing which element
  // the application marks ready and cannot rescue a failed general read.
  const targeted=role.endsWith('_TARGETED')
  const exe=role==='WAIT'?process.env.CB:process.env[role.replace(/_TARGETED$/,'')]
  if(!exe && !['CB','WAIT'].includes(role))continue
  const input=docs.map(({html,selector})=>{
   if(targeted){
    const field=selector+' b.ready'
    return JSON.stringify({op:'text',mode:'live',html,selector:field,wait:field})
   }
   return JSON.stringify({op:'text',mode:'live',html,selector,visible:true,wait:role==='WAIT'?'.ready':''})
  }).join('\n')+'\n'
  const p=spawnSync(exe,process.platform==='darwin'?['--offline-sandbox']:[],{encoding:'utf8',input,timeout:20000})
  assert.equal(p.status,0,p.stderr)
  const rows=p.stdout.trim().split('\n').map(JSON.parse)
  assert.equal(rows.length,docs.length)
  const count={}
  const cases=rows.map((v,i)=>{
   const {kind,delay,price}=docs[i]
   const state=v.error?'refused':v.settled===false||v.warning||v.empty?'signaled':v.result===price?'matched':'silent_mismatch'
   count[state]=(count[state]||0)+1
   return {kind,delay,price,state,reply:v}
  })
  results[role]={count,cases}
  console.error(role,count)
 }
 console.log(JSON.stringify(results,null,2))
 const {matched=0,signaled=0}=results.CB.count
 assert.equal(matched + signaled,docs.length,
  'Candidate returned an incorrect, refused or missing price without a pending signal. Use CB for the source build and PUB for the preview.')
 assert.ok(matched>=80)
 assert.equal(results.WAIT.count.matched,100)
 assert.equal(results.CB_TARGETED.count.matched,100)
 if(results.PUB_TARGETED)assert.equal(results.PUB_TARGETED.count.matched,100)
}
main().catch(err=>{console.error(err);process.exitCode=1})
