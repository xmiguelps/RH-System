// Grava em video o roteiro de 6 minutos da apresentacao (docs/demo/roteiro-6-minutos.md): um passeio pelas areas
// principais do site nos tres perfis (Lucas, Rafael e Helena), com legendas de "o que dizer", cursor e clique visiveis.
// Serve de plano B (o video) e de ensaio.
//
//   SITE=https://<site>.azurewebsites.net node deploy/azure/gravar-passeio.mjs <pasta-de-saida> [--sem-alterar] [--sem-legendas] [--teste]
//
// Pre-requisitos: o ambiente no ar com o seed da demonstracao e os exemplos (docs/azure/passo-a-passo.md), `npm ci` no
// front-end (traz o playwright-core) e o Microsoft Edge instalado. Grava um .webm na pasta; para MP4:
//   ffmpeg -ss 1.2 -i <arquivo>.webm -c:v libx264 -crf 23 -pix_fmt yuv420p -movflags +faststart -an passeio.mp4
// ATENCAO: sem --sem-alterar o roteiro ALTERA o sistema (o Lucas registra a entrada, o Rafael aprova e a Helena confirma o
// pedido de ferias do Lucas, o Lucas baixa um holerite): use um ambiente de demonstracao, nunca um com dados reais.
// --sem-alterar percorre as mesmas telas mas so MOSTRA os tres botoes que alteram (o cursor para em cima, sem clicar); serve
// para ensaiar sem gastar o pedido de ferias do seed (que so roda uma vez). --sem-legendas grava so as acoes (cursor e cliques),
// sem a barra de "Fala: ..." e sem o cartao final de numeros, com os mesmos tempos; serve para narrar por cima. --teste so mostra
// a abertura e o login do Lucas.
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
const SEM_ALTERAR = process.argv.includes('--sem-alterar')
const SEM_LEGENDAS = process.argv.includes('--sem-legendas')
fs.mkdirSync(PASTA, { recursive: true })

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
const passo = (t) => (SEM_LEGENDAS ? Promise.resolve() : p.evaluate((x) => window.__demo?.passo(x), t))
const legenda = (t) => (SEM_LEGENDAS ? Promise.resolve() : p.evaluate((x) => window.__demo?.legenda(x), t))
const quieto = () => p.waitForLoadState('networkidle', { timeout: 8000 }).catch(() => {})

async function mover(loc) {
  await loc.first().scrollIntoViewIfNeeded().catch(() => {})
  const b = await loc.first().boundingBox()
  if (!b) throw new Error('elemento sem posicao: ' + loc.toString())
  const x = b.x + b.width / 2
  const y = b.y + b.height / 2
  await p.mouse.move(x, y, { steps: 26 })
  return { x, y }
}
async function clicar(loc, { depois = 600 } = {}) {
  const { x, y } = await mover(loc)
  await pausa(300)
  await p.mouse.click(x, y)
  await pausa(depois)
}
// Clique que ALTERA o sistema: com --sem-alterar o cursor so para em cima do botao.
async function clicarQueAltera(loc, { depois = 600 } = {}) {
  if (!SEM_ALTERAR) return clicar(loc, { depois })
  await mover(loc)
  await pausa(depois + 900)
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
  await p.waitForURL((u) => !u.pathname.startsWith('/entrar'), { timeout: 60000, waitUntil: 'commit' })
  await quieto()
  await pausa(900)
}
async function sair() {
  await clicar(p.getByRole('button', { name: 'Sair' }), { depois: 300 })
  await p.waitForURL((u) => u.pathname.startsWith('/entrar'), { timeout: 15000 })
  await quieto()
}
// Alguns controles sao botoes e outros links (o leitor de tela nao liga, o roteiro tambem nao).
const botaoOuLink = (nome) => p.getByRole('button', { name: nome }).or(p.getByRole('link', { name: nome }))
const menu = (nome) => p.locator('nav').getByRole('link', { name: nome }).first()
// Abre uma tela pelo menu lateral, legenda e espera o tempo dado.
async function tela(nome, texto, ms = 4500) {
  await clicar(menu(nome))
  await quieto()
  if (texto) await legenda(texto)
  await pausa(ms)
}
// Confirma o dialogo de decisao, se o botao abriu um.
async function confirmarDialogo(nomes) {
  const botao = p.getByRole('dialog').getByRole('button', { name: nomes })
  if (await botao.count()) await clicarQueAltera(botao, { depois: 1500 })
}

// ---------------------------------------------------------------- roteiro
await p.goto(SITE + '/entrar')
await quieto()

// ABERTURA (0:00 a 0:30)
await passo('Abertura')
await legenda('Fala: o RH System é um sistema web de RH, no ar no Azure, com HTTPS. Tem três perfis: funcionário, gestor e RH.')
await ate(12)
await legenda('Fala: o menu muda conforme o perfil. Vou passar pelas áreas principais de cada um: o Lucas (funcionário), o Rafael (gestor) e a Helena (RH).')
await ate(29)

if (TESTE) {
  await passo('Funcionário')
  await tentar('login-lucas', () => entrar('lucas.pereira'))
  await legenda('Fala: a tela inicial junta o que a pessoa precisa no dia.')
  await pausa(5000)
  await p.evaluate(() => window.__demo.cartao('RH System em números', ['226 operações na API', '48 tabelas no banco de dados', '5.733 testes automatizados']))
  await pausa(3000)
  await p.screenshot({ path: path.join(PASTA, 'teste-cartao.png') })
  await ctx.close()
  await navegador.close()
  console.log('teste concluido')
  process.exit(0)
}

// FUNCIONARIO: LUCAS (0:30 a 2:00)
await passo('Perfil 1 de 3 · Funcionário (Lucas)')
await tentar('login-lucas', () => entrar('lucas.pereira'))
await tentar('inicio-e-ponto', async () => {
  await legenda('Fala: a tela inicial junta o que o Lucas precisa no dia: o ponto, o banco de horas, as férias e os avisos.')
  await pausa(4000)
  await legenda('Fala: ele registra a entrada pelo cartão. A hora vem do servidor, não do computador dele.')
  await clicarQueAltera(p.getByRole('button', { name: /^Registrar entrada/ }))
  await quieto()
})
await ate(60)
await tentar('meu-ponto', () => tela(/^Meu ponto/, 'Fala: em "Meu ponto" ele vê o espelho do mês, com as horas somadas, e pode pedir ajuste ou enviar um atestado.', 8000))
await ate(76)
await tentar('ferias', async () => {
  await tela(/^Férias/, 'Fala: em "Férias" ele vê o saldo, os períodos e os pedidos.', 3500)
  await clicar(p.getByText('Pedir férias', { exact: true }).first())
  await quieto()
  await p.getByLabel('Primeiro dia').fill('2027-03-08')
  await pausa(400)
  await p.getByLabel('Último dia').fill('2027-03-22')
  await legenda('Fala: ao pedir, o sistema confere saldo, antecedência e sobreposição antes de aceitar. Aqui só mostramos o formulário.')
  await pausa(6000)
  await clicar(p.getByRole('button', { name: 'Cancelar' }), { depois: 600 })
})
await ate(98)
await tentar('holerite', async () => {
  await tela(/^Holerites/, 'Fala: os holerites ficam guardados no armazenamento do Azure. O download usa um link temporário, que vale poucos minutos.', 2500)
  const botao = p.getByRole('button', { name: /Baixar|Abrir|Ver/ }).first()
  const [download] = await Promise.all([p.waitForEvent('download', { timeout: 15000 }).catch(() => null), clicar(botao, { depois: 2500 })])
  if (download) log('download: ' + download.suggestedFilename())
})
await ate(112)
await tentar('resto-do-menu', async () => {
  await tela(/^Avisos/, 'Fala: no resto do menu, os avisos do RH...', 3500)
  await tela(/^Treinamentos/, 'Fala: ...os treinamentos, com certificado ao concluir...', 3500)
  await tela(/^Benefícios/, 'Fala: ...e os benefícios que a pessoa tem.', 3500)
})
await ate(122)

// GESTOR: RAFAEL (2:00 a 3:15)
await passo('Perfil 2 de 3 · Gestor (Rafael)')
await tentar('login-rafael', async () => {
  await sair()
  await legenda('Fala: agora o Rafael, gestor de Tecnologia, entra. O menu dele é outro.')
  await entrar('rafael.costa')
})
await tentar('painel-da-equipe', async () => {
  await tela(/^Painel da equipe/, 'Fala: o gestor só enxerga o próprio setor: quem está trabalhando hoje, as férias da equipe e o que espera a aprovação dele.', 7000)
})
await ate(150)
await tentar('gestor-aprova', async () => {
  await legenda('Fala: o pedido do Lucas chegou aqui. O Rafael aprova: é a primeira etapa; depois o pedido vai ao RH.')
  const cartao = p.getByText(/Lucas Pereira pediu/).first().locator('xpath=ancestor::*[.//button[normalize-space(.)="Aprovar"]][1]')
  await clicarQueAltera(cartao.getByRole('button', { name: 'Aprovar' }), { depois: 1200 })
  await confirmarDialogo(/^(Aprovar|Confirmar)/)
  await quieto()
  await pausa(2500)
})
await ate(166)
await tentar('ponto-da-equipe', () => tela(/^Ponto da equipe/, 'Fala: no ponto da equipe ele analisa os pedidos de ajuste e os atestados do setor.', 6000))
await ate(180)
await tentar('formularios-e-advertencias', async () => {
  await tela(/^Formulários/, 'Fala: e participa do que o RH pede ao setor, como a avaliação da equipe...', 5000)
  await tela(/^Advertências/, 'Fala: ...e das advertências.', 5000)
})
await ate(196)

// RH: HELENA (3:15 a 5:35)
await passo('Perfil 3 de 3 · RH (Helena)')
await tentar('login-helena', async () => {
  await sair()
  await legenda('Fala: por fim, a Helena, do RH, entra. Ela enxerga a empresa toda.')
  await entrar('helena.martins')
})
await tentar('painel-rh', async () => {
  await tela(/^Painel/, 'Fala: o painel reúne o que precisa de atenção: pedidos de férias e de benefícios, quem está trabalhando agora e os treinamentos em andamento.', 7000)
})
await ate(224)
await tentar('rh-confirma', async () => {
  await legenda('Fala: o pedido que o Rafael aprovou chegou aqui. A Helena confirma: é a segunda etapa.')
  await clicar(p.getByRole('link', { name: 'Revisar' }).first())
  await quieto()
  await pausa(2500)
  // Com --sem-alterar o Rafael nao aprovou, entao o pedido do Lucas nao chegou: mostra o primeiro que esperar o RH.
  const doLucas = p.getByText(/Lucas Pereira/).first().locator('xpath=ancestor::*[.//button[normalize-space(.)="Confirmar"]][1]').getByRole('button', { name: 'Confirmar' })
  await clicarQueAltera((await doLucas.count()) ? doLucas : p.getByRole('button', { name: 'Confirmar' }), { depois: 1200 })
  await confirmarDialogo(/^(Confirmar|Aprovar)/)
  await quieto()
  await pausa(2000)
})
await ate(244)
await tentar('colaboradores', async () => {
  await tela(/^Colaboradores/, 'Fala: em "Colaboradores" o RH cadastra e acompanha as pessoas, com filtros por setor e situação.', 5000)
  await legenda('Fala: dá para adicionar uma pessoa ou importar uma planilha, e enviar os holerites de todos de uma vez.')
  await mover(botaoOuLink('Adicionar colaborador'))
  await pausa(3000)
  await mover(botaoOuLink(/Enviar holerites em lote/))
  await pausa(3000)
})
await ate(284)
await tentar('treinamentos-e-formularios', async () => {
  await tela(/^Treinamentos/, 'Fala: treinamentos obrigatórios, com certificado...', 4500)
  await tela(/^Formulários/, 'Fala: ...e formulários de admissão, avaliação e pesquisa.', 4500)
})
await ate(299)
await tentar('ponto-e-cadastros', async () => {
  await tela(/^Ponto e feriados/, 'Fala: o espelho de ponto de todos e os feriados...', 4500)
  await tela(/^Cadastros/, 'Fala: ...e as tabelas de apoio, como cargos e setores, que viram as opções do sistema.', 4500)
})
await ate(315)
await tentar('auditoria', async () => {
  await tela(/^Log de auditoria/, 'Fala: tudo o que foi feito fica no log de auditoria: quem, quando e o quê. Nenhuma tela edita nem apaga esse registro.', 7000)
})
await ate(335)

// SEGURANCA POR PERFIL E FECHAMENTO (5:35 a 6:00)
await passo('Segurança: cada perfil vê só o seu')
await tentar('sem-permissao', async () => {
  await sair()
  await legenda('Fala: e se o Lucas tentar abrir uma página do RH digitando o endereço?')
  await entrar('lucas.pereira')
  await p.goto(SITE + '/rh/painel')
  await quieto()
  await legenda('Fala: o sistema recusa: o perfil vem da sessão, e a API também responde 403. Cada pessoa só vê o que é dela.')
  await pausa(5500)
})
if (!SEM_LEGENDAS) {
  await passo('Fechamento')
  await legenda('Fala: para fechar, o projeto em números.')
  await p.evaluate(() => window.__demo.cartao('RH System em números', [
    '226 operações na API, descritas em um contrato OpenAPI',
    '48 tabelas no banco de dados MySQL, com 36 gatilhos e 28 procedures',
    '5.733 testes automatizados e 13 casos de teste aprovados no sistema real',
    'No ar no Azure, com HTTPS, banco gerenciado e e-mail',
    'Fica como melhoria: aplicativo móvel, ponto offline e perfil Admin',
  ]))
  await pausa(8000)
} else {
  await pausa(2000)
}

await ctx.close()
const video = await p.video()?.path()
await navegador.close()
console.log('video gravado em', video)
