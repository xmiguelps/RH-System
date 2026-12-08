import { createRequire } from 'node:module'
import path from 'node:path'
import { pathToFileURL } from 'node:url'
const require = createRequire(new URL('../../../front-end/package.json', import.meta.url))
const { chromium } = require('playwright-core')
const aqui = path.dirname(new URL(import.meta.url).pathname.replace(/^\//, ''))
const figs = path.join(aqui, 'figs')
const navegador = await chromium.launch({ executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe' })
const ctx = await navegador.newContext({ deviceScaleFactor: 2, viewport: { width: 1400, height: 900 } })
for (let i = 1; i <= 10; i++) {
  const pag = await ctx.newPage()
  await pag.goto(pathToFileURL(path.join(figs, `d${String(i).padStart(2, '0')}.html`)).href)
  await pag.waitForFunction(() => document.title !== '', null, { timeout: 60000 })
  const titulo = await pag.title()
  if (titulo !== 'pronto') { console.log(`d${i}: ${titulo}`); await pag.close(); continue }
  const alvo = await pag.locator('#alvo')
  await alvo.screenshot({ path: path.join(figs, `d${String(i).padStart(2, '0')}.png`) })
  const caixa = await alvo.boundingBox()
  console.log(`d${i}: ok ${Math.round(caixa.width)}x${Math.round(caixa.height)}`)
  await pag.close()
}
await navegador.close()
