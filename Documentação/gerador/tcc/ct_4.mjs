import { abrir, entrar, sairDaSessao, BASE, API, tokenDe } from './comum.mjs'
import { sql, gravar, executar, evidencia } from './ct_base.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()
const NL = String.fromCharCode(10)
const TAB = String.fromCharCode(9)
const tab = (s) => s.split(TAB).join(' | ')
const LUCAS = 4

async function api(caminho, token) {
  const r = await fetch(API + caminho, { headers: token ? { authorization: 'Bearer ' + token } : {} })
  const texto = await r.text()
  let corpo = null
  try { corpo = JSON.parse(texto) } catch { /* nao e JSON */ }
  return { status: r.status, corpo, texto }
}

// CT10 - consultar o proprio holerite (e nao conseguir o de outra pessoa)
await executar('CT10', async () => {
  await sairDaSessao(contexto)
  await entrar(pagina, 'lucas.pereira')
  await pagina.goto(BASE + '/eu/holerites')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await evidencia(pagina, 'ct10-lista')
  const linha = pagina.locator('tr', { hasText: 'Outubro de 2026' })
  const esperaResposta = pagina.waitForResponse((r) => /\/api\/eu\/holerites\/\d+\/download/.test(r.url()))
  pagina.on('popup', (p) => void p.close().catch(() => {}))
  await linha.getByRole('button', { name: /Baixar PDF/ }).click()
  const resposta = await esperaResposta
  const link = await resposta.json()
  const idDoHolerite = (/holerites\/(\d+)\/download/.exec(resposta.url()) ?? [])[1]
  const pdf = await fetch(link.url)
  const bytes = Buffer.from(await pdf.arrayBuffer())
  const comeco = bytes.subarray(0, 5).toString('latin1')
  await evidencia(pagina, 'ct10-baixado')

  // o holerite de outra pessoa (id 2 = Bruno Azevedo) com o token do Lucas
  const { corpo } = await tokenDe('lucas.pereira')
  const token = corpo.tokenDeAcesso
  const alheio = await api('/api/eu/holerites/2/download', token)
  const semLogin = await api('/api/eu/holerites/7/download', null)
  const dono = sql(`select ID_FUNCIONARIO from HOLERITES where ID_HOLERITE=${idDoHolerite}`)
  const alheioNoBanco = sql('select ID_FUNCIONARIO from HOLERITES where ID_HOLERITE=2')
  const ok = resposta.status() === 200 && comeco === '%PDF-' && bytes.length > 500 && dono === String(LUCAS) && [403, 404].includes(alheio.status) && semLogin.status === 401
  gravar('CT10', {
    status: ok ? 'Aprovado' : 'Reprovado',
    obtido: `O funcionário Lucas Pereira abriu “Holerites” e usou “Baixar PDF” em “Outubro de 2026”. A API respondeu ${resposta.status()} com um link temporário de arquivo; o arquivo baixado tem ${bytes.length} bytes e começa com “${comeco}”, ou seja, é um PDF. O holerite baixado (id ${idDoHolerite}) pertence ao funcionário ${dono} (Lucas) no banco. Com o mesmo login, pedir o holerite de outra pessoa (id 2, do funcionário ${alheioNoBanco}) devolveu ${alheio.status}${alheio.corpo?.codigo ? ` (${alheio.corpo.codigo})` : ''} e nenhum link; sem login, o pedido do holerite do próprio Lucas devolveu ${semLogin.status}.`,
  })
})

// CT11 - consultar um aviso publicado
await executar('CT11', async () => {
  await sairDaSessao(contexto)
  await entrar(pagina, 'lucas.pereira')
  await pagina.goto(BASE + '/eu/avisos')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  const consulta = `select VISUALIZADO, ifnull(date_format(DATA_VISUALIZACAO,'%d/%m/%Y %H:%i'),'-') from AVISOS_VISUALIZACOES where ID_AVISO=3 and ID_FUNCIONARIO=${LUCAS}`
  const antes = sql(consulta)
  await evidencia(pagina, 'ct11-lista')
  await pagina.getByRole('button', { name: /Abrir o aviso Atualização do cadastro/ }).click().catch(async () => {
    await pagina.getByText('Atualização do cadastro').first().click()
  })
  await pagina.waitForTimeout(2200)
  const d = pagina.getByRole('dialog')
  const conteudo = ((await d.innerText().catch(() => '')) || '').replace(/\s+/g, ' ').trim()
  await evidencia(pagina, 'ct11-aviso-aberto')
  const depois = sql(consulta)
  const mostrouTitulo = /Atualização do cadastro/.test(conteudo)
  const mostrouTexto = /Confira seus dados/.test(conteudo)
  gravar('CT11', {
    status: mostrouTitulo && mostrouTexto && depois.startsWith('1') && antes.startsWith('0') ? 'Aprovado' : 'Reprovado',
    obtido: `O funcionário Lucas Pereira abriu o aviso publicado “Atualização do cadastro” na lista de avisos. A janela mostrou o título, o texto (“${conteudo.replace(/Atualização do cadastro/, '').trim().slice(0, 160)}”) e os dados do aviso. No banco, a linha dele em AVISOS_VISUALIZACOES (visualizado | data) passou de “${tab(antes)}” para “${tab(depois)}”.`,
  })
})

// CT12 - acesso sem permissao
await executar('CT12', async () => {
  await sairDaSessao(contexto)
  await entrar(pagina, 'lucas.pereira')
  await pagina.goto(BASE + '/rh/colaboradores')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await pagina.waitForTimeout(1200)
  const aviso = ((await pagina.getByText(/não tem permissão/i).first().textContent().catch(() => '')) || '').trim()
  const listou = await pagina.getByRole('table').count()
  await evidencia(pagina, 'ct12-bloqueado-tela')
  const { corpo } = await tokenDe('lucas.pereira')
  const t = corpo.tokenDeAcesso
  const rotas = ['/api/rh/funcionarios', '/api/rh/avisos', '/api/rh/auditoria']
  const funcionario = []
  for (const r of rotas) funcionario.push([r, (await api(r, t)).status])
  const semToken = []
  for (const r of rotas) semToken.push([r, (await api(r, null)).status])
  // gestor tambem nao entra nas rotas de RH
  const g = await tokenDe('rafael.costa')
  const gestor = (await api('/api/rh/funcionarios', g.corpo.tokenDeAcesso)).status
  const bloqueouTudo = funcionario.every(([, s]) => s === 403) && semToken.every(([, s]) => s === 401) && gestor === 403
  gravar('CT12', {
    status: aviso && listou === 0 && bloqueouTudo ? 'Aprovado' : 'Reprovado',
    obtido: `Com o login do funcionário Lucas Pereira (perfil Funcionário), abrir o endereço /rh/colaboradores mostrou “${aviso}” e nenhuma tabela de colaboradores. Pela API, com o token dele: ${funcionario.map(([r, s]) => `${r} → ${s}`).join('; ')}. Sem token: ${semToken.map(([r, s]) => `${r} → ${s}`).join('; ')}. Com o token de um gestor (Rafael Costa), /api/rh/funcionarios → ${gestor}.`,
  })
})

// CT13 - integridade referencial no banco
await executar('CT13', async () => {
  const antes = sql('select count(*) from PONTOS where ID_FUNCIONARIO=999999')
  const totalAntes = sql('select count(*) from PONTOS')
  const erro1 = sql("insert into PONTOS (ID_FUNCIONARIO, DATA, HORAS_TRABALHADAS, CARGA_HORARIA) values (999999, curdate(), 8.00, 8.00)")
  const erro2 = sql("insert into BENEFICIOS_FUNCIONARIOS (ID_FUNCIONARIO, ID_BENEFICIO, STATUS_PEDIDO, BENEFICIO_ATIVO, DATA_PEDIDO) values (999999, 1, 'PENDENTE', 0, now())")
  const depois = sql('select count(*) from PONTOS where ID_FUNCIONARIO=999999')
  const totalDepois = sql('select count(*) from PONTOS')
  const existe = sql('select count(*) from FUNCIONARIOS where ID_FUNCIONARIO=999999')
  const limpo = (s) => s.replace(/^ERRO:\s*/, '').replace(/^ERROR /, 'ERRO ').split(NL)[0].slice(0, 330)
  const barrou = erro1.startsWith('ERRO') && /1452/.test(erro1) && erro2.startsWith('ERRO') && /1452/.test(erro2)
  gravar('CT13', {
    status: barrou && antes === '0' && depois === '0' && totalAntes === totalDepois ? 'Aprovado' : 'Reprovado',
    obtido: `Direto no MySQL, o funcionário 999999 não existe (${existe} linha em FUNCIONARIOS). A inserção de um ponto para ele foi recusada com: ${limpo(erro1)}. A inserção de um benefício para ele também foi recusada: ${limpo(erro2)}. A contagem de linhas de PONTOS continuou ${totalAntes} (${totalDepois} depois) e nenhuma linha ficou para o funcionário 999999.`,
  })
})

await navegador.close()
