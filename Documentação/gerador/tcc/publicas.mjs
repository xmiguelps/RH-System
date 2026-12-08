import { chromium, BASE, RAIZ } from './comum.mjs'
import fs from 'node:fs'
let navegador
for (const canal of ['msedge', 'chrome']) { try { navegador = await chromium.launch({ channel: canal, headless: true }); break } catch {} }
// largura do cartao em pixels reais, para conferir a altura do subtexto da logo
for (const dpr of [1, 2]) {
  const ctx = await navegador.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: dpr, locale: 'pt-BR' })
  const p = await ctx.newPage()
  await p.goto(BASE + '/entrar')
  await p.waitForLoadState('networkidle').catch(() => {})
  await p.waitForTimeout(800)
  const caixa = await p.getByRole('img', { name: 'RH System' }).boundingBox()
  console.log('dpr', dpr, 'logo', caixa)
  await p.screenshot({ path: RAIZ + `telas/x-login-dpr${dpr}.png` })
  await ctx.close()
}
await navegador.close()
