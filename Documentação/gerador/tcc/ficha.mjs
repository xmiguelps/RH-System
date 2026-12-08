import { abrir, entrar, foto, BASE } from './comum.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()
await entrar(pagina, 'helena.martins')
await pagina.goto(BASE + '/rh/colaboradores')
await pagina.waitForLoadState('networkidle').catch(() => {})
const linha = pagina.locator('tr', { hasText: 'Lucas Pereira' }).first()
await linha.getByRole('button', { name: /Abrir ficha/ }).click().catch(async () => { await linha.getByText('Abrir ficha').click() })
await pagina.waitForTimeout(1500)
console.log('url', pagina.url())
await foto(pagina, '04-ficha-colaborador.png', { espera: 1500 })
const abas = await pagina.$$eval('[role=tab], [role=tablist] button', (els) => els.map((e) => e.textContent.trim()))
console.log('abas', JSON.stringify(abas))
for (const nome of ['Ponto', 'Férias', 'Holerites', 'Documentos', 'Advertências']) {
  const alvo = pagina.getByRole('tab', { name: new RegExp('^' + nome) }).first()
  if (await alvo.count()) {
    await alvo.click()
    await foto(pagina, '04-ficha-' + nome.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '') + '.png', { espera: 1200 })
  }
}
await navegador.close()
