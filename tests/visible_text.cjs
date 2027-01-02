// Differential check against Chromium innerText. Use only local, script-free
// input. Count explicit refusals separately from complete, correct replies.
const assert = require('node:assert/strict')
const { spawnSync } = require('node:child_process')
const { chromium } = require(process.env.PW || 'playwright-core')

const cases = []
function add(id, body, style = '') {
  cases.push({id, html: '<!doctype html><style>' + style + '</style><body><main>' + body + '</main>'})
}
for (const property of ['visibility', 'display', 'content-visibility']) {
  const off = property === 'display' ? 'none' : 'hidden'
  const on = property === 'display' ? 'inline' : 'visible'
  for (const value of ['inherit', 'unset', 'invalid', 'revert', 'initial', on, 'var(--off)', 'var(--missing,' + off + ')']) {
    const body = '<span><b>old</b></span><i>new</i>'
    const root = ':root{--off:' + off + '}'
    const rule = property + ':' + value
    const id = property + '/' + value
    add(id + '/ancestor', body, root + 'span{' + property + ':' + off + '} b{' + rule + '}')
    add(id + '/override', body, root + ' b{' + property + ':' + off + ';' + rule + '}')
    add(id + '/alone', body, root + ' b{' + rule + '}')
  }
}
add('keyword/inline-inherited', '<div style="--State:none"><b style="display:var(--State)">gone</b>new</div>')
add('keyword/invalid-computed', '<b style="--d:wat;display:none;display:var(--d)">old</b>new')
add('keyword/nested', '<b style="--a:var(--b);--b:none;display:var(--a)">old</b>new')
for (const tag of ['s', 'input', 'button', 'fieldset', 'svg', 'dialog', 'label', 'textarea',
  'select', 'video', 'audio', 'object', 'meter', 'progress', 'datalist', 'rt', 'rp', 'option',
  'optgroup', 'legend', 'ruby', 'details', 'summary']) {
  add('element/' + tag, 'now<' + tag + '>old</' + tag + '>new')
}
for (const value of ['none', 'contents', 'inline', 'block', 'inherit', 'unset', 'revert', 'invalid',
  'initial', 'var(--foo)', 'var(--foo,none)', 'inline grid', 'inline flow-root', 'inline flex',
  '-webkit-box', 'inline-block']) {
  add('hidden/' + value, '<b hidden style="display:' + value + '">old</b>new')
}
for (const value of ['lowercase', 'uppercase', 'none', 'inherit', 'unset', 'initial', 'revert']) {
  add('transform/' + value, '<div>Abc <span style="text-transform:' + value + '">Def</span></div>',
      'div{text-transform:uppercase} span{text-transform:lowercase}')
}
assert.equal(new Set(cases.map(c => c.id)).size, cases.length)
assert.equal(new Set(cases.map(c => c.html)).size, cases.length)

function read(exe) {
  const input = cases.map(({html}) => JSON.stringify({
    op:'text', selector:'main', mode:'static', visible:true, html
  })).join('\n') + '\n'
  const p = spawnSync(exe, process.platform === 'darwin' ? ['--offline-sandbox'] : [],
                      {encoding:'utf8', input, timeout:20000})
  assert.equal(p.status, 0, p.stderr)
  const replies = p.stdout.trim().split('\n').map(JSON.parse)
  assert.equal(replies.length, cases.length)
  return replies
}

async function run() {
  assert.ok(process.env.CB, 'Set CB to the candidate executable')
  const browser = await chromium.launch({headless:true})
  const expected = []
  try {
    const page = await browser.newPage({offline:true, javaScriptEnabled:false})
    for (const {html} of cases) {
      await page.setContent(html)
      expected.push((await page.locator('main').innerText()).replace(/\s+/g, ' ').trim())
    }
  } finally {
    await browser.close()
  }
  const results = {}
  for (const role of ['BASE', 'CB']) {
    if (!process.env[role]) continue
    const counts = {correct:0, refused:0, wrong:0}
    read(process.env[role]).forEach((reply, i) => {
      if (reply.error === 'visibility_unresolved' && !('result' in reply)) counts.refused++
      else if (!reply.error && !reply.warning && reply.settled !== false && reply.result === expected[i]) counts.correct++
      else {
        counts.wrong++
        console.error(role, cases[i].id, 'expected', expected[i], 'received', reply)
      }
    })
    results[role] = counts
  }
  console.log(JSON.stringify({cases:cases.length, results}))
  assert.equal(results.CB.wrong, 0)
  assert.ok(results.CB.correct >= 100, 'Refusing more cases is not a fix')
}
run().catch(error => { console.error(error); process.exitCode = 1 })
