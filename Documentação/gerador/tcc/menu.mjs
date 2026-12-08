import { chromium, BASE, RAIZ, SENHA, dominio } from './comum.mjs'
let navegador
for (const canal of ['msedge', 'chrome']) { try { navegador = await chromium.launch({ channel: canal, headless: true }); break } catch {} }
for (const dpr of [1, 2]) {
  const ctx = await navegador.newContext({ viewport: { width: 1440, height: 900 }, deviceScaleFactor: dpr, locale: 'pt-BR' })
  const p = await ctx.newPage()
  await p.goto(BASE + '/entrar')
  await p.getByLabel('E-mail').fill('lucas.pereira' + dominio)
  await p.getByLabel('Senha').fill(SENHA)
  await p.getByRole('button', { name: 'Entrar' }).click()
  await p.waitForURL((u) => !u.pathname.startsWith('/entrar'))
  await p.waitForLoadState('networkidle').catch(() => {})
  await p.waitForTimeout(800)
  const caixa = await p.getByRole('img', { name: 'RH System' }).boundingBox()
  console.log('dpr', dpr, caixa)
  await p.screenshot({ path: RAIZ + `telas/x-menu-dpr${dpr}.png`, clip: { x: 0, y: 0, width: 240, height: 130 } })
  await ctx.close()
}
await navegador.close()
