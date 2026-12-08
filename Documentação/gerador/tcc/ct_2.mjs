import { abrir, entrar, sairDaSessao, BASE, API, SENHA, dominio, tokenDe } from './comum.mjs'
import { sql, gravar, executar, evidencia } from './ct_base.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()

const LUCAS = 4

// CT05 - registrar ponto (com a ordem das batidas conferida na API)
await executar('CT05', async () => {
  const BRUNO = 11
  await sairDaSessao(contexto)
  await entrar(pagina, 'bruno.azevedo')
  await pagina.goto(BASE + '/eu/meu-ponto')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  const consulta = `select m.TIPO_MARCACAO, date_format(m.DATA_HORA_MARCACAO,'%H:%i:%s'), m.ORIGEM from PONTOS_MARCACOES m join PONTOS p on p.ID_PONTO=m.ID_PONTO where p.ID_FUNCIONARIO=${BRUNO} and p.DATA=curdate() order by m.DATA_HORA_MARCACAO`
  const antes = sql(consulta).split(String.fromCharCode(10)).filter(Boolean)
  const botao = pagina.getByRole('button', { name: /^Registrar entrada/ }).first()
  const rotulo = (await botao.textContent()).trim()
  await botao.click()
  await pagina.waitForTimeout(2000)
  await evidencia(pagina, 'ct05-ponto-registrado')
  const depois = sql(consulta).split(String.fromCharCode(10)).filter(Boolean)
  const proximo = (await pagina.getByRole('button', { name: /^Registrar/ }).first().textContent().catch(() => '')).trim()
  // ordem das batidas: agora o servidor espera a saida para o almoco; pedir ENTRADA de novo deve ser recusado
  const { corpo } = await tokenDe('bruno.azevedo')
  const r = await fetch(API + '/api/eu/ponto/marcacoes', { method: 'POST', headers: { 'content-type': 'application/json', authorization: 'Bearer ' + corpo.tokenDeAcesso }, body: JSON.stringify({ tipoEsperado: 'ENTRADA' }) })
  const recusa = await r.json().catch(() => ({}))
  const final = sql(consulta).split(String.fromCharCode(10)).filter(Boolean)
  const nova = depois[depois.length - 1]?.replace(/	/g, ' ') ?? ''
  gravar('CT05', {
    status: depois.length === antes.length + 1 && r.status === 409 && final.length === depois.length ? 'Aprovado' : 'Reprovado',
    obtido: `Com o botão “${rotulo}”, a batida foi gravada: o dia de hoje do funcionário Bruno Azevedo passou de ${antes.length} para ${depois.length} marcação no banco (tipo, hora do servidor e origem = ${nova}). O botão seguinte passou a ser “${proximo}”. Ao pedir uma ENTRADA fora da ordem pela API, o servidor devolveu ${r.status} (${recusa.codigo ?? recusa.title ?? ''}) e nada foi gravado (continuaram ${final.length} marcação).`,
  })
})

// CT06 - pedido de ajuste de ponto com justificativa
await executar('CT06', async () => {
  await pagina.goto(BASE + '/eu/meu-ponto')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  const antes = Number(sql(`select count(*) from PONTOS_MANUTENCOES where ID_FUNCIONARIO=${LUCAS}`))
  await pagina.locator('tr', { hasText: '01/12' }).getByRole('button', { name: 'Pedir ajuste' }).click()
  const d = pagina.getByRole('dialog')
  await d.getByRole('combobox').nth(1).click()
  await pagina.getByRole('option', { name: /Saída 17:01/ }).click()
  await d.getByLabel(/Hora da batida/).fill('17:10')
  await d.getByLabel('Justificativa').fill('Registrei a saída com atraso; a saída real foi às 17h10 (teste dos casos de teste).')
  await evidencia(pagina, 'ct06-pedido-preenchido')
  await d.getByRole('button', { name: 'Enviar pedido' }).click()
  await pagina.waitForTimeout(2500)
  await evidencia(pagina, 'ct06-pedido-enviado')
  const depois = Number(sql(`select count(*) from PONTOS_MANUTENCOES where ID_FUNCIONARIO=${LUCAS}`))
  const linha = sql(`select STATUS_SOLICITACAO, left(JUSTIFICATIVA,40), RESULTADO_GESTOR, date_format(DATA_SOLICITACAO,'%Y-%m-%d %H:%i') from PONTOS_MANUTENCOES where ID_FUNCIONARIO=${LUCAS} order by ID_MANUTENCAO_PONTO desc limit 1`).replace(/\t/g, ' | ')
  const itens = sql(`select count(*) from PONTOS_MANUTENCOES_ITENS i join PONTOS_MANUTENCOES m on m.ID_MANUTENCAO_PONTO=i.ID_MANUTENCAO_PONTO where m.ID_FUNCIONARIO=${LUCAS}`)
  const naTela = await pagina.getByText(/Em análise|Aguardando/).first().textContent().catch(() => '')
  gravar('CT06', {
    status: depois === antes + 1 ? 'Aprovado' : 'Reprovado',
    obtido: `O pedido de correção da saída do dia 01/12 (de 17:01 para 17:10), com justificativa, foi enviado e gravado em PONTOS_MANUTENCOES (de ${antes} para ${depois} pedidos do funcionário). Situação inicial no banco (status | justificativa | resultado do gestor | data) = ${linha}; ${itens} item(ns) de batida proposta. Na tela, “Meus pedidos de ajuste” passou a mostrar: “${(naTela || '').trim()}”.`,
  })
})

await navegador.close()
