// Local synthetic differential probes. Run CB=/absolute/path/to/crimson PW=/path/to/playwright-core node enter-probe.cjs >probes.json
// Requires the measured build or compatible JSONL protocol and a Playwright Chromium install. Offline pages only.
const {chromium}=require(process.env.PW||'playwright')
const {spawnSync}=require('node:child_process')
const assert=require('node:assert/strict')
const cb=process.env.CB
const input='<input id=q>'
const button='<button id=b type=submit>Go</button>'
const forms=(inside=input+button)=>'<form id=f>'+inside+'</form>'
const on=(target,type,code)=>target+'.addEventListener("'+type+'",function(e){'+code+'});'
const show=(s)=>'o.textContent+="'+s+'";'
const key=(where,body,el='q')=>on(el,where,'if(e.key==="Enter"){'+body+'}')
const submit=on('f','submit','e.preventDefault();'+show('S'))
const click=on('b','click',show('C'))
const cancel='e.preventDefault();'
const area='<textarea id=q></textarea>'
const cases=[]
const add=(name,markup,script,fill='x')=>cases.push({name,markup,script,fill})
add('form-button',forms(),submit)
add('form-button-with-click',forms(),click+submit)
add('form-single',forms(input),submit)
add('form-two-no-button',forms(input+'<input>'),submit)
add('form-disabled-default',forms(input+'<button id=b disabled>Stop</button><button>Other</button>'),submit)
add('form-external-button','<button id=b form=f>Go</button>'+forms(input),submit+click)
add('form-required',forms('<input id=q required>'+button),on('q','invalid',show('I'))+submit+click,null)
add('form-novalidate',forms('<input id=q required><button id=b formnovalidate>Go</button>'),on('q','invalid',show('I'))+submit+click,null)
add('form-click-cancel',forms(),on('b','click',show('X')+cancel)+submit)
add('form-keydown-cancel',forms(),key('keydown',show('K')+cancel)+click+submit)
add('form-keypress-cancel',forms(),key('keypress',show('P')+cancel)+click+submit)
add('form-beforeinput-cancel',forms(),on('q','beforeinput','if(e.inputType==="insertLineBreak"){'+show('B')+cancel+'}')+submit)
add('form-submitter',forms(),on('f','submit',cancel+'o.textContent+=e.submitter?e.submitter.id:"none";'))
add('form-swap-default',forms(input+button+'<button id=other>Other</button>'),key('keydown','b.disabled=true;'+show('K'))+submit+click)
add('form-hint-only',forms('<input id=q enterkeyhint=next>'+button),submit)
add('button-activate','<button id=q type=button>Open</button>',on('q','click',show('C')),null)
add('anchor-activate','<a id=q href="#local">Open</a>',on('q','click',show('C')+cancel),null)
add('keydown-only',input,key('keydown',show('K')))
add('keypress-only',input,key('keypress',show('P')))
add('keyup-only',input,key('keyup',show('U')))
add('change-only',input,on('q','change',show('G')))
add('delegated-keydown',input,key('keydown',show('D'),'document'))
add('legacy-charCode',input,on('q','keypress','if(e.charCode===13){'+show('P')+'}'))
add('keyboard-composed',input,key('keydown','if(e.composed){'+show('K')+'}'))
add('event-order',input,key('keydown',show('K'))+key('keypress',show('P'))+on('q','change',show('G'))+key('keyup',show('U')))
add('keydown-microtask',input,key('keydown','Promise.resolve().then(function(){'+show('M')+'});')+key('keyup',show('U')))
add('combo-accept',forms('<input id=q role=combobox aria-expanded=true>'+button),key('keydown',cancel+show('A'))+submit)
add('textarea-break',area,on('q','input','if(q.value.indexOf("\\n")>=0){'+show('N')+'}'))
add('textarea-cancel',area,on('q','beforeinput','if(e.inputType==="insertLineBreak"){'+show('B')+cancel+'}'))
add('textarea-send',area,key('keydown',cancel+show('S')))
add('editing-host','<div id=q contenteditable=true>test</div>',on('q','input','if(e.inputType==="insertParagraph"){'+show('P')+'}'),null)
add('unrelated-listener',input+'<input id=r>',key('keydown',show('R'),'document.getElementById("r")'))
add('input-only',input,on('q','input',show('T')))
add('controlled-filter',input,on('q','input','o.textContent=q.value;')+key('keydown',show('!')))
add('two-effects-risk',forms(),key('keydown',show('K'))+submit)
const pageFor=t=>'<!doctype html><body>'+t.markup+'<p id=o>.</p><script>var q=document.getElementById("q"),o=document.getElementById("o"),b=document.getElementById("b"),f=document.getElementById("f");'+t.script+'</script></body>'
function crimson(t,route){
 const args=[{op:'open',html:pageFor(t),mode:'live'}]
 const add=a=>args.push({...a,revision:args.length})
 if(route==='combined')add({op:'fillAndEnter',target:'#q',value:t.fill,observe:'#o'})
 else{
   if(t.fill!==null)add({op:'fill',target:'#q',value:t.fill})
   if(route==='enter')add({op:'press',target:'#q',value:'Enter',observe:'#o'})
   if(route==='button')add({op:'click',target:'#b',observe:'#o'})
 }
 args.push({op:'text',selector:'#o'})
 const p=spawnSync(cb,process.platform==='darwin'?['--offline-sandbox']:[],{input:args.map(a=>JSON.stringify(a)).join('\n')+'\n',encoding:'utf8',timeout:5000})
 assert.equal(p.status,0,p.stderr)
 const ans=p.stdout.trim().split('\n').map(s=>JSON.parse(s))
 assert.equal(ans.length,args.length)
 const step=ans.at(-2)
 return {value:ans.at(-1).result??null,error:ans.find(a=>a.error)?.error||null,receipt:step.receipt||null}
}
async function chromiumCase(context,t,route){
 const p=await context.newPage()
 try{
   p.setDefaultTimeout(2500)
   const errors=[];p.on('pageerror',e=>errors.push(e.message))
   await p.setContent(pageFor(t))
   const q=p.locator('#q')
   if(t.fill===null)await q.focus()
   else await q.fill(t.fill)
   if(route==='enter')await p.keyboard.press('Enter')
   if(route==='button')await p.locator('#b').click({timeout:550})
   if(route==='request')await p.evaluate(()=>document.querySelector('#f').requestSubmit())
   if(route==='submitter')await p.evaluate(()=>document.querySelector('#f').requestSubmit(document.querySelector('#b')))
   if(route==='script')await p.evaluate(()=>{const q=document.querySelector('#q');for(const name of ['keydown','keypress','keyup']){const ok=q.dispatchEvent(new KeyboardEvent(name,{key:'Enter',code:'Enter',bubbles:true,cancelable:true,composed:true}));if(!ok&&name==='keydown')break}})
   const v=await p.locator('#o').textContent()
   assert.deepEqual(errors,[])
   return v
 }finally{await p.close()}
}
;(async()=>{
 const browser=await chromium.launch({headless:true})
 try{
  const context=await browser.newContext({offline:true,serviceWorkers:'block'})
  const rows=[]
  for(const t of cases){
   const choices=['enter','fill','script']
   if(t.markup.includes('id=f'))choices.push('request')
   if(t.markup.includes('id=b')&&!t.markup.includes('id=b disabled'))choices.push('button','submitter')
   const chrome={}
   for(const k of choices)chrome[k]=await chromiumCase(context,t,k)
   const c={enter:crimson(t,'enter')}
   if(t.fill!==null)c.combined=crimson(t,'combined')
   if(choices.includes('button'))c.button=crimson(t,'button')
   rows.push({name:t.name,chrome,crimson:c})
  }
  console.log(JSON.stringify({browser:browser.version(),rows},null,2))
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1})
