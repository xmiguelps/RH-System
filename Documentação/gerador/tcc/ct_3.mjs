import { abrir, entrar, sairDaSessao, BASE } from './comum.mjs'
import { sql, gravar, executar, evidencia } from './ct_base.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()
const NL = String.fromCharCode(10)
const tab = (s) => s.split(String.fromCharCode(9)).join(' | ')

// CT07 - associar funcionario a treinamento (inscricao)
await executar('CT07', async () => {
  const PATRICIA = 9
  await sairDaSessao(contexto)
  await entrar(pagina, 'patricia.gomes')
  await pagina.goto(BASE + '/eu/treinamentos')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  const consulta = `select t.TITULO, tf.STATUS_TREINAMENTO from TREINAMENTOS_FUNCIONARIOS tf join TREINAMENTOS t on t.ID_TREINAMENTO=tf.ID_TREINAMENTO where tf.ID_FUNCIONARIO=${PATRICIA}`
  const antes = sql(consulta).split(NL).filter(Boolean)
  await evidencia(pagina, 'ct07-antes')
  await pagina.getByText(/Quero me inscrever/).first().click()
  await pagina.waitForTimeout(2000)
  const aviso = (await pagina.getByText(/Inscrição feita/).first().textContent().catch(() => '')).trim()
  await evidencia(pagina, 'ct07-inscricao')
  const depois = sql(consulta).split(NL).filter(Boolean)
  gravar('CT07', {
    status: depois.length === antes.length + 1 ? 'Aprovado' : 'Reprovado',
    obtido: `Na lista de treinamentos disponíveis, a funcionária Patrícia Gomes usou “Quero me inscrever” e a tela confirmou com “${aviso}”. No banco, os vínculos dela em TREINAMENTOS_FUNCIONARIOS passaram de ${antes.length} para ${depois.length} (treinamento | situação = ${tab(depois[depois.length - 1] ?? '')}).`,
  })
})

// CT08 - responder formulario (admissao: nao anonimo, resposta ligada a pessoa)
await executar('CT08', async () => {
  const JULIA = 12
  await sairDaSessao(contexto)
  await entrar(pagina, 'julia.andrade')
  await pagina.goto(BASE + '/eu/formularios')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await evidencia(pagina, 'ct08-lista')
  const consulta = `select r.ID_FORMULARIO, r.ID_FORMULARIO_PERGUNTA, r.ID_FUNCIONARIO, left(r.RESPOSTA,30) from FORMULARIOS_RESPOSTAS r where r.ID_FORMULARIO=2 and r.ID_FUNCIONARIO=${JULIA}`
  const antes = sql(consulta).split(NL).filter(Boolean)
  await pagina.getByText(/Responder/).first().click()
  await pagina.waitForTimeout(1800)
  console.log('url', pagina.url())
  const textos = ['Tereza Andrade, (11) 90000-0200', 'Banco Exemplo, agência 0001, conta 12345-6']
  for (let i = 0; i < textos.length; i++) {
    await pagina.getByRole('textbox').first().fill(textos[i])
    if (i === 0) await evidencia(pagina, 'ct08-preenchido')
    const ultima = i === textos.length - 1
    await pagina.getByRole('button', { name: ultima ? /Enviar/ : /Próxima/ }).first().click()
    await pagina.waitForTimeout(1200)
  }
  await pagina.waitForTimeout(1500)
  await evidencia(pagina, 'ct08-enviado')
  const depois = sql(consulta).split(NL).filter(Boolean)
  const msg = (await pagina.getByRole('status').allTextContents().catch(() => [])).join(' / ').trim()
  gravar('CT08', {
    status: depois.length === antes.length + 2 ? 'Aprovado' : 'Reprovado',
    obtido: `A funcionária Júlia Andrade preencheu as 2 perguntas obrigatórias do Formulário de admissão e enviou${msg ? ` (a tela mostrou: “${msg}”)` : ''}. Em FORMULARIOS_RESPOSTAS passaram a existir ${depois.length} linhas (antes ${antes.length}), cada uma com o id do formulário, o id da pergunta e o id da funcionária (formulário | pergunta | funcionária | início da resposta): ${depois.map(tab).join(' ; ')}.`,
  })
})

// CT09 - beneficio: pedido da pessoa e aprovacao do RH
await executar('CT09', async () => {
  const LUCAS = 4
  await sairDaSessao(contexto)
  await entrar(pagina, 'lucas.pereira')
  await pagina.goto(BASE + '/eu/beneficios')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  const consulta = `select b.NOME_BENEFICIO, bf.STATUS_PEDIDO, bf.BENEFICIO_ATIVO from BENEFICIOS_FUNCIONARIOS bf join BENEFICIOS b on b.ID_BENEFICIO=bf.ID_BENEFICIO where bf.ID_FUNCIONARIO=${LUCAS} order by bf.ID_BENEFICIO_FUNCIONARIOS`
  const antes = sql(consulta).split(NL).filter(Boolean)
  await pagina.getByText('Quero aderir').first().click()
  const d = pagina.getByRole('dialog')
  await d.getByRole('checkbox', { name: /Autorizo o desconto/ }).check()
  const inicio = new Date(); inicio.setDate(inicio.getDate() + 20)
  await d.getByLabel('Começar em').fill(inicio.toISOString().slice(0, 10))
  await evidencia(pagina, 'ct09-pedido')
  await d.getByRole('button', { name: 'Enviar pedido' }).click()
  await pagina.waitForTimeout(2500)
  const pedido = sql(consulta).split(NL).filter(Boolean)
  await evidencia(pagina, 'ct09-pedido-enviado')
  // RH analisa
  await sairDaSessao(contexto)
  await entrar(pagina, 'helena.martins')
  await pagina.goto(BASE + '/rh/pedidos-de-beneficios')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await evidencia(pagina, 'ct09-rh-lista')
  const cartao = pagina.locator('li, tr, article, div').filter({ hasText: 'Lucas Pereira' }).filter({ has: pagina.getByRole('button', { name: /Aprovar/ }) }).last()
  await cartao.getByRole('button', { name: /Aprovar/ }).first().click()
  await pagina.waitForTimeout(1200)
  const confirmar = pagina.getByRole('dialog').getByRole('button', { name: /Aprovar|Confirmar/ })
  if (await confirmar.count()) await confirmar.first().click()
  await pagina.waitForTimeout(2500)
  await evidencia(pagina, 'ct09-rh-aprovado')
  const depois = sql(consulta).split(NL).filter(Boolean)
  gravar('CT09', {
    status: pedido.length === antes.length + 1 && /APROV/i.test(depois[depois.length - 1] ?? '') ? 'Aprovado' : 'Reprovado',
    obtido: `O funcionário Lucas Pereira pediu adesão ao plano odontológico (com autorização de desconto em folha); o pedido foi gravado em BENEFICIOS_FUNCIONARIOS com a situação “${tab((pedido[pedido.length - 1] ?? '').split(String.fromCharCode(9)).slice(1).join(String.fromCharCode(9)))}” (nome | situação | ativo). Depois a Helena Martins (RH) aprovou na tela de pedidos de benefícios, e o vínculo passou a: ${tab(depois[depois.length - 1] ?? '')}.`,
  })
})

await navegador.close()
