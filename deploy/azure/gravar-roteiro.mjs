// Grava em video o roteiro de 6 minutos da apresentacao do site (docs/demo/roteiro-6-minutos.md), com legendas
// de "o que dizer", cursor e clique visiveis. Serve de plano B (o video) e de ensaio.
//
//   SITE=https://<site>.azurewebsites.net node deploy/azure/gravar-roteiro.mjs <pasta-de-saida> [--teste]
//
// Pre-requisitos: o ambiente no ar com o seed da demonstracao e os exemplos (docs/azure/passo-a-passo.md), `npm ci` no
// front-end (traz o playwright-core) e o Microsoft Edge instalado. Grava um .webm na pasta; para MP4:
//   ffmpeg -ss 1.2 -i <arquivo>.webm -c:v libx264 -crf 23 -pix_fmt yuv420p -movflags +faststart -an roteiro.mjs.mp4
// ATENCAO: o roteiro ALTERA o sistema (bate o ponto do Diego, cria o pedido de ferias dele e o aprova, aprova um pedido de
// beneficio, baixa um holerite): use um ambiente de demonstracao, nunca um com dados reais. --teste so mostra a abertura e o
// login do Diego, sem alterar nada.
import { createRequire } from 'node:module'
import fs from 'node:fs'
import path from 'node:path'
import { instalarOverlay } from './gravacao-legendas.mjs'
const exigir = createRequire(new URL('../../front-end/package.json', import.meta.url))
const { chromium } = exigir('playwright-core')

const SITE = process.env.SITE
if (!SITE) {
  console.error('Defina SITE, por exemplo: SITE=https://<site>.azurewebsites.net')
  process.exit(2)
}
const SENHA = 'Demo#RH2026'
const DOMINIO = '@rhsystem-demo.example'
const PASTA = path.resolve(process.argv[2] ?? '.')
const TESTE = process.argv.includes('--teste')
fs.mkdirSync(PASTA, { recursive: true })

// (a camada de legendas, cursor e cartao final esta em gravacao-legendas.mjs)

// ---------------------------------------------------------------- navegador e ajudantes
const navegador = await chromium.launch({ channel: 'msedge', headless: true, args: ['--lang=pt-BR'], ignoreDefaultArgs: ['--hide-scrollbars'] })
const ctx = await navegador.newContext({
  viewport: { width: 1280, height: 720 },
  locale: 'pt-BR',
  timezoneId: 'America/Sao_Paulo',
  recordVideo: { dir: PASTA, size: { width: 1280, height: 720 } },
  acceptDownloads: true,
})
await ctx.addInitScript(instalarOverlay)
const p = await ctx.newPage()
const T0 = Date.now()
const pausa = (ms) => p.waitForTimeout(ms)
const ate = async (s) => { const falta = T0 + s * 1000 - Date.now(); if (falta > 0) await pausa(falta); else console.log(`   (atraso de ${Math.round(-falta / 1000)} s em ${s} s)`) }
const log = (m) => console.log(`[${String(Math.round((Date.now() - T0) / 1000)).padStart(3)} s] ${m}`)
const passo = (t) => p.evaluate((x) => window.__demo?.passo(x), t)
const legenda = (t) => p.evaluate((x) => window.__demo?.legenda(x), t)
const quieto = () => p.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {})

async function clicar(loc, { depois = 600 } = {}) {
  await loc.first().scrollIntoViewIfNeeded().catch(() => {})
  const b = await loc.first().boundingBox()
  if (!b) throw new Error('elemento sem posicao: ' + loc.toString())
  const x = b.x + b.width / 2
  const y = b.y + b.height / 2
  await p.mouse.move(x, y, { steps: 26 })
  await pausa(300)
  await p.mouse.click(x, y)
  await pausa(depois)
}
async function digitar(loc, texto, atraso = 45) {
  await clicar(loc, { depois: 150 })
  await loc.first().pressSequentially(texto, { delay: atraso })
}
async function tentar(nome, fn) {
  try {
    await fn()
    log('ok: ' + nome)
    return true
  } catch (e) {
    log('FALHOU: ' + nome + ' -> ' + String(e.message).split('\n')[0].slice(0, 160))
    await p.screenshot({ path: path.join(PASTA, 'falha-' + nome.replace(/\W+/g, '-') + '.png') }).catch(() => {})
    return false
  }
}
async function entrar(usuario) {
  if (!p.url().includes('/entrar')) await p.goto(SITE + '/entrar')
  await quieto()
  await digitar(p.getByLabel('E-mail'), usuario + DOMINIO, 35)
  await digitar(p.getByLabel('Senha'), SENHA, 35)
  await clicar(p.getByRole('button', { name: 'Entrar' }), { depois: 300 })
  await p.waitForURL((u) => !u.pathname.startsWith('/entrar'), { timeout: 30000 })
  await quieto()
  await pausa(900)
}
async function sair() {
  await clicar(p.getByRole('button', { name: 'Sair' }), { depois: 300 })
  await p.waitForURL((u) => u.pathname.startsWith('/entrar'), { timeout: 15000 })
  await quieto()
}
const menu = (nome) => p.locator('nav').getByRole('link', { name: nome }).first()

// ---------------------------------------------------------------- roteiro
await p.goto(SITE + '/entrar')
await quieto()

// ABERTURA (0:00 a 0:25)
await passo('Abertura')
await legenda('Fala: o RH System é um sistema web de RH, com três perfis: funcionário, gestor e RH. Está no ar no Azure, com HTTPS.')
await ate(9)
await legenda('Fala: vou mostrar o dia a dia de três pessoas: o Diego (funcionário), o Rafael (gestor) e a Helena (RH).')
await ate(24)

if (TESTE) {
  await passo('Passo 1 de 5 · O funcionário no dia a dia')
  await tentar('login-diego', () => entrar('diego.farias'))
  await legenda('Fala: o Diego entra e vê o dia dele: ponto, banco de horas, férias, avisos e treinamentos.')
  await pausa(5000)
  await p.evaluate(() => window.__demo.cartao('RH System em números', ['226 operações na API', '48 tabelas no banco de dados', '5.733 testes automatizados']))
  await pausa(3000)
  await p.screenshot({ path: path.join(PASTA, 'teste-cartao.png') })
  await ctx.close()
  await navegador.close()
  console.log('teste concluido')
  process.exit(0)
}

// PASSO 1: FUNCIONARIO, PONTO E ESPELHO (0:25 a 1:15)
await passo('Passo 1 de 5 · O funcionário no dia a dia')
await tentar('login-diego', () => entrar('diego.farias'))
await legenda('Fala: o Diego entra e já vê o dia dele: o ponto, o banco de horas, as férias, os avisos e os treinamentos.')
await ate(37)
await tentar('registrar-entrada', async () => {
  await legenda('Fala: ele registra a entrada pelo cartão. A hora é a do servidor, e o sistema cuida de intervalo, jornada e banco de horas.')
  await clicar(p.getByRole('button', { name: /^Registrar entrada/ }))
  await quieto()
})
await ate(50)
await tentar('meu-ponto', async () => {
  await legenda('Fala: em "Meu ponto" ele confere o espelho do mês, com as horas somadas, e pode pedir ajuste se esquecer uma batida.')
  await clicar(menu(/^Meu ponto/))
  await quieto()
})
await ate(75)

// PASSO 2: FERIAS EM DUAS ETAPAS (1:15 a 3:00)
await passo('Passo 2 de 5 · Férias em duas etapas (gestor e RH)')
await tentar('pedir-ferias', async () => {
  await legenda('Fala: o Diego pede 15 dias de férias. O sistema confere o saldo e a antecedência mínima antes de aceitar.')
  await clicar(menu(/^Férias/))
  await quieto()
  await clicar(p.getByText('Pedir férias', { exact: true }).first())
  await quieto()
  await p.getByLabel('Primeiro dia').fill('2027-03-08')
  await pausa(400)
  await p.getByLabel('Último dia').fill('2027-03-22')
  await pausa(1500)
  await digitar(p.getByLabel(/Mensagem para/), 'Viagem em família, já combinei a cobertura com a equipe.', 35)
  await pausa(1200)
  await legenda('Fala: o pedido vai primeiro para o gestor dele, o Rafael, e depois para o RH. Cada decisão gera um e-mail.')
  await clicar(p.getByRole('button', { name: 'Enviar pedido' }), { depois: 1500 })
  await quieto()
})
await ate(122)
await tentar('gestor-aprova', async () => {
  await sair()
  await legenda('Fala: agora o Rafael, o gestor, entra e vê o pedido no Painel da equipe.')
  await entrar('rafael.costa')
  await clicar(menu(/^Painel da equipe/))
  await quieto()
  await pausa(2500)
  await legenda('Fala: ele aprova o pedido do Diego. Esta é a primeira etapa: só o gestor do setor aprova.')
  const cartao = p.getByText(/Diego Farias pediu/).first().locator('xpath=ancestor::*[.//button[normalize-space(.)="Aprovar"]][1]')
  await clicar(cartao.getByRole('button', { name: 'Aprovar' }), { depois: 1200 })
  const confirmar = p.getByRole('dialog').getByRole('button', { name: /^(Aprovar|Confirmar)/ })
  if (await confirmar.count()) await clicar(confirmar, { depois: 1500 })
  await quieto()
})
await ate(152)
await tentar('rh-confirma', async () => {
  await sair()
  await legenda('Fala: por fim, a Helena, do RH, confirma. É a segunda etapa; depois dela o Diego vê o pedido como aprovado.')
  await entrar('helena.martins')
  await clicar(p.getByRole('button', { name: 'Revisar' }).or(p.getByRole('link', { name: 'Revisar' })))
  await quieto()
  await pausa(2000)
  const cartao = p.getByText(/Diego Farias/).first().locator('xpath=ancestor::*[.//button[normalize-space(.)="Confirmar"]][1]')
  await clicar(cartao.getByRole('button', { name: 'Confirmar' }), { depois: 1200 })
  const confirmar = p.getByRole('dialog').getByRole('button', { name: /^(Confirmar|Aprovar)/ })
  if (await confirmar.count()) await clicar(confirmar, { depois: 1500 })
  await quieto()
})
await ate(180)

// PASSO 3: PAINEL DO RH E BENEFICIOS (3:00 a 4:00)
await passo('Passo 3 de 5 · O painel do RH')
await tentar('painel-rh', async () => {
  await clicar(menu(/^Painel/))
  await quieto()
  await legenda('Fala: o painel do RH reúne o que precisa de atenção: pedidos de férias e de benefícios, admissões, quem está trabalhando agora e as últimas alterações.')
  await pausa(7000)
})
await ate(200)
await tentar('beneficio-aprova', async () => {
  await legenda('Fala: nos pedidos de benefícios, o RH analisa e aprova. Um benefício só fica ativo depois de aprovado.')
  await p.goto(SITE + '/rh/pedidos-de-beneficios')
  await quieto()
  await pausa(2500)
  await clicar(p.getByRole('button', { name: /^Aprovar/ }).first(), { depois: 1200 })
  const confirmar = p.getByRole('dialog').getByRole('button', { name: /^(Aprovar|Confirmar)/ })
  if (await confirmar.count()) await clicar(confirmar, { depois: 1500 })
  await quieto()
})
await ate(222)
await tentar('auditoria', async () => {
  await legenda('Fala: e tudo o que foi feito fica no log de auditoria: quem, quando e o quê. Nenhuma tela edita nem apaga esse registro.')
  await clicar(menu(/^Log de auditoria/))
  await quieto()
  await pausa(3000)
})
await ate(240)

// PASSO 4: HOLERITE (4:00 a 4:45)
await passo('Passo 4 de 5 · Holerite e arquivos')
await tentar('holerite', async () => {
  await sair()
  await legenda('Fala: agora o Lucas, um funcionário, entra para ver o holerite.')
  await entrar('lucas.pereira')
  await clicar(menu(/^Holerites/))
  await quieto()
  await pausa(2500)
  await legenda('Fala: os holerites ficam guardados no armazenamento do Azure. O download usa um link temporário, que vale poucos minutos.')
  const botao = p.getByRole('button', { name: /Baixar|Abrir|Ver/ }).first()
  const [download] = await Promise.all([p.waitForEvent('download', { timeout: 15000 }).catch(() => null), clicar(botao, { depois: 2500 })])
  if (download) log('download: ' + download.suggestedFilename())
})
await ate(285)

// PASSO 5: SEGURANCA POR PERFIL (4:45 a 5:30)
await passo('Passo 5 de 5 · Segurança: cada perfil vê só o seu')
await tentar('sem-permissao', async () => {
  await legenda('Fala: e se o Lucas tentar abrir uma página do RH digitando o endereço? O sistema recusa: o perfil vem da sessão, e a API também responde 403.')
  await pausa(3500)
  await p.goto(SITE + '/rh/painel')
  await quieto()
  await pausa(4500)
})
await ate(318)

// FECHAMENTO (5:30 a 6:00)
await passo('Fechamento')
await legenda('Fala: para fechar, o projeto em números.')
await p.evaluate(() => window.__demo.cartao('RH System em números', [
  '226 operações na API, descritas em um contrato OpenAPI',
  '48 tabelas no banco de dados MySQL, com 36 gatilhos e 28 procedures',
  '5.733 testes automatizados e 13 casos de teste aprovados no sistema real',
  'No ar no Azure, com HTTPS, banco gerenciado e e-mail',
  'Fica como melhoria: aplicativo móvel, ponto offline e perfil Admin',
]))
await ate(360)

await ctx.close()
const video = await p.video()?.path()
await navegador.close()
console.log('video gravado em', video)
