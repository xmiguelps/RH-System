import { abrir, entrar, RAIZ } from './comum.mjs'
const { navegador, contexto } = await abrir(1440, 900)
const p = await contexto.newPage()
await entrar(p, 'helena.martins')
await p.waitForTimeout(1500)
await p.screenshot({ path: RAIZ + 'logo-menu.png', clip: { x: 0, y: 0, width: 640, height: 420 } })
const img = await p.locator('aside img[alt="RH System"]').evaluate((e) => ({ ok: e.complete && e.naturalWidth > 0, w: e.width, h: e.height, src: e.getAttribute('src') }))
console.log(JSON.stringify(img))
await navegador.close()
