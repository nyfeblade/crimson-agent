// Optional integration test. Use PW=/absolute/path/to/playwright-core for an
// existing installation, or install playwright-core in the test environment.
const assert = require('node:assert/strict')
const { spawn } = require('node:child_process')
const { once } = require('node:events')
const { createServer } = require('node:http')
const { createInterface } = require('node:readline')
const { chromium } = require(process.env.PW || 'playwright-core')

async function run() {
  const html = `<!doctype html><title>Test form</title>
    <h2>Preferences</h2>
    <input value="replace me">
    <button id="apply">Apply</button>
    <button id="disabled" disabled>Disabled</button>
    <button id="hidden" style="display:none">Hidden</button>
    <p id="result">No changes</p>
    <script>
      let count = 0
      for (const type of ['keydown', 'keypress', 'keyup']) {
        document.querySelector('input').addEventListener(type, e => {
          document.querySelector('#result').textContent += ' ' + e.type + ':' + e.key
        })
      }
      for (const button of document.querySelectorAll('button')) {
        button.addEventListener('click', () => {
          document.querySelector('#result').textContent =
            ++count + ' ' + button.id + ' ' + document.querySelector('input').value
        })
      }
    </script>`
  const server = createServer((req, res) => {
    res.setHeader('content-type', 'text/html')
    res.end(html)
  })
  server.listen(0, '127.0.0.1')
  await once(server, 'listening')
  const origin = 'http://127.0.0.1:' + server.address().port
  const child = spawn(process.argv[2] || 'bin/crimson',
    ['serve', '--workers', '1', '--port', '0', '--origin', origin],
    { stdio: ['ignore', 'pipe', 'inherit'] })
  let browser
  try {
    const reader = createInterface({ input: child.stdout })
    const [base] = await Promise.race([
      once(reader, 'line'),
      once(child, 'exit').then(() => { throw Error('Crimson exited during startup') })
    ])
    browser = await chromium.connectOverCDP(base, { timeout: 5000 })
    const page = await browser.newPage()
    page.setDefaultTimeout(1800)
    await page.goto(origin)
    assert.equal(await page.locator('h2').textContent(), 'Preferences')
    assert.equal(await page.getByRole('heading').innerText(), 'Preferences')
    assert.equal(await page.evaluate(() => document.documentElement.parentNode === document), true)
    const field = page.locator('input')
    await field.fill('First')
    await field.fill('Éire')
    await field.press('Enter')
    assert.equal(await page.locator('#result').textContent(), 'No changes keydown:Enter keypress:Enter keyup:Enter')
    await page.locator('#apply').click()
    const result = page.locator('#result')
    assert.equal(await result.innerText(), '1 apply Éire')
    for (const selector of ['#disabled', '#hidden', 'button', '#missing']) {
      await assert.rejects(page.locator(selector).click({ timeout: 220 }))
    }
    assert.equal(await result.textContent(), '1 apply Éire')
    await page.reload()
    assert.equal(await result.textContent(), 'No changes')
    console.log('Playwright CDP locator checks passed')
  } finally {
    if (browser) await browser.close().catch(() => {})
    child.kill()
    server.closeAllConnections()
    server.close()
  }
}

run().catch(error => { console.error(error); process.exitCode = 1 })
