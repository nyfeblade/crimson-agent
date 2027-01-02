// Optional Chromium reference for tests/capture_ready.py --chromium.
// Both engines load the same fixture in fresh contexts. The fixture reports
// lifecycle order, DOM state, decoded dimensions and geometry over loopback.
const { chromium } = require(process.env.PW || 'playwright-core')
const assert = require('node:assert/strict')
const fs = require('node:fs')

async function compare() {
  const input = JSON.parse(fs.readFileSync(0, 'utf8'))
  assert.match(input.origin, /^http:\/\/127\.0\.0\.1:\d+$/)
  const browser = await chromium.launch({ headless: true, chromiumSandbox: true })
  try {
    for (const { path, trace, images, png } of input.pages) {
      const page = await browser.newPage({ viewport: { width: 100, height: 80 }, deviceScaleFactor: 1 })
      const requests = []
      page.on('request', req => requests.push(new URL(req.url()).pathname))
      const reported = page.waitForResponse(res => res.url().startsWith(input.origin + '/trace/'), { timeout: 5000 })
      await page.goto(input.origin + path, { waitUntil: 'load', timeout: 5000 })
      await reported
      // Parser-discovered images can finish on either side of
      // DOMContentLoaded. Both must occur exactly once before window.load.
      const observed = requests.pop()
      assert.deepEqual(requests, [path, ...images], path)
      assert.match(observed, /^\/trace\/[LE]*D[LE]*W\//, path)
      assert.equal(observed.replace('D', ''), '/trace/' + trace.replace('D', ''), path)
      const reference = await page.screenshot({ type: 'png' })
      // Decode both PNGs into sRGB pixels. Different encoders need not
      // choose the same filters, compression or ancillary chunks.
      await page.goto('about:blank')
      const mismatches = await page.evaluate(async frames => {
        const canvas = document.createElement('canvas')
        canvas.width = 100
        canvas.height = 80
        const ctx = canvas.getContext('2d')
        const data = []
        for (const frame of frames) {
          const img = new Image()
          img.src = 'data:image/png;base64,' + frame
          await img.decode()
          if (img.width !== 100 || img.height !== 80) throw new Error('Unexpected viewport')
          ctx.clearRect(0, 0, 100, 80)
          ctx.drawImage(img, 0, 0)
          data.push(ctx.getImageData(0, 0, 100, 80).data)
        }
        return data[0].reduce((n, v, i) => n + Number(v !== data[1][i]), 0)
      }, [png, reference.toString('base64')])
      assert.equal(mismatches, 0, path)
      console.log('PASS', path, trace, observed, 'matching requests and RGBA')
      await page.close()
    }
  } finally {
    await browser.close()
  }
}
compare().catch(error => { console.error(error); process.exitCode = 1 })
