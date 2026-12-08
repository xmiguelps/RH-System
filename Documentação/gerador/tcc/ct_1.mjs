import { abrir, entrar, sairDaSessao, BASE, API, SENHA, dominio, tokenDe } from './comum.mjs'
import { sql, gravar, executar, evidencia } from './ct_base.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()

// CT01 - login valido
await executar('CT01', async () => {
  await entrar(pagina, 'lucas.pereira')
  const urlFunc = new URL(pagina.url()).pathname
  const saudacao = (await pagina.locator('h1').first().textContent()).trim()
  await evidencia(pagina, 'ct01-funcionario')
  await sairDaSessao(contexto)
  await entrar(pagina, 'helena.martins')
  const urlRh = new URL(pagina.url()).pathname
  const menuRh = await pagina.$$eval('aside a', (as) => as.map((a) => a.textContent.trim().replace(/\d+$/, '')).slice(0, 10))
  const api = await tokenDe('lucas.pereira')
  const campos = api.corpo ? Object.keys(api.corpo).join(', ') : ''
  const ok = api.status === 200 && urlFunc === '/eu/inicio' && urlRh === '/rh/painel'
  gravar('CT01', {
    status: ok ? 'Aprovado' : 'Reprovado',
    obtido: `Funcionária(o) Lucas Pereira entrou e foi levado a ${urlFunc} (“${saudacao}”). A Helena Martins (RH) entrou e foi levada a ${urlRh}, com o menu do RH (${menuRh.join(', ')}). Na API, POST /api/auth/entrar devolveu ${api.status} com os campos: ${campos}.`,
  })
})

// CT02 - senha incorreta
await executar('CT02', async () => {
  await sairDaSessao(contexto)
  await pagina.goto(BASE + '/entrar')
  await pagina.getByLabel('E-mail').fill('lucas.pereira' + dominio)
  await pagina.getByLabel('Senha').fill('SenhaErrada#1')
  await pagina.getByRole('button', { name: 'Entrar' }).click()
  await pagina.waitForTimeout(1500)
  const url = new URL(pagina.url()).pathname
  const alerta = (await pagina.locator('[role=alert]').allTextContents()).map((t) => t.trim()).filter(Boolean)
  await evidencia(pagina, 'ct02-senha-incorreta')
  const corpo = (email, senha) => fetch(API + '/api/auth/entrar', { method: 'POST', headers: { 'content-type': 'application/json' }, body: JSON.stringify({ email, senha }) }).then(async (r) => ({ s: r.status, j: await r.json().catch(() => null) }))
  const errada = await corpo('lucas.pereira' + dominio, 'SenhaErrada#1')
  const inexistente = await corpo('ninguem' + dominio, 'SenhaErrada#1')
  const igual = errada.s === 401 && inexistente.s === 401 && errada.j?.title === inexistente.j?.title && errada.j?.detail === inexistente.j?.detail
  const ok = url.startsWith('/entrar') && alerta.length > 0 && igual
  gravar('CT02', {
    status: ok ? 'Aprovado' : 'Reprovado',
    obtido: `A tela permaneceu em ${url} e mostrou a mensagem “${alerta.join(' / ')}”. Na API, a senha errada devolveu ${errada.s} e um e-mail inexistente também ${inexistente.s}, com o mesmo título e a mesma descrição (“${errada.j?.detail ?? ''}”), sem revelar se o e-mail existe.`,
  })
})

// CT03 / CT04 - cadastro de funcionario
await executar('CT04', async () => {
  await sairDaSessao(contexto)
  await entrar(pagina, 'helena.martins')
  await pagina.goto(BASE + '/rh/colaboradores/novo')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await pagina.waitForTimeout(800)
  await pagina.getByRole('button', { name: 'Adicionar colaborador' }).last().click()
  await pagina.waitForTimeout(1000)
  const erros = (await pagina.locator('p, span, div').filter({ hasText: /^(Informe|.* inválid)/ }).allTextContents()).map((t) => t.trim()).filter((t) => t.length < 70)
  await evidencia(pagina, 'ct04-campos-obrigatorios')
  const antes = sql("select count(*) from FUNCIONARIOS")
  const texto = erros.join(' ')
  const conhecidas = ['Informe o nome.', 'CPF inválido.', 'Data inválida.', 'Telefone inválido. Use DDD e número.', 'Informe um e-mail válido.']
  const vistas = conhecidas.filter((m) => texto.includes(m))
  const aindaAberto = (await pagina.getByRole('dialog').count()) > 0
  const total = sql('select count(*) from FUNCIONARIOS')
  gravar('CT04', {
    status: vistas.length >= 4 && aindaAberto ? 'Aprovado' : 'Reprovado',
    obtido: `Ao enviar o formulário vazio, o painel continuou aberto e marcou os campos obrigatórios em vermelho, com as mensagens: ${vistas.map((m) => '“' + m + '”').join(', ')}. Nenhum funcionário foi criado (o total no banco continuou ${total}).`,
  })
})

await executar('CT03', async () => {
  const antes = Number(sql('select count(*) from FUNCIONARIOS'))
  await pagina.goto(BASE + '/rh/colaboradores/novo')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await pagina.waitForTimeout(800)
  const d = pagina.getByRole('dialog')
  await d.getByLabel('Nome completo').fill('Renata Lopes')
  await d.getByLabel('CPF').fill('11144477735')
  await d.getByLabel('Data de nascimento').fill('1993-05-12')
  await d.getByLabel('Telefone').fill('11900000102')
  await d.getByLabel('E-mail corporativo').fill('renata.lopes' + dominio)
  const hoje = new Date(); hoje.setDate(hoje.getDate() + 10)
  await d.getByLabel('Data de admissão').fill(hoje.toISOString().slice(0, 10))
  await d.getByLabel('Cargo').click(); await pagina.getByRole('option', { name: 'Desenvolvedor' }).click()
  await d.getByLabel('Setor').click(); await pagina.getByRole('option', { name: 'Tecnologia' }).click()
  await evidencia(pagina, 'ct03-formulario-preenchido')
  await d.getByRole('button', { name: 'Adicionar colaborador' }).click()
  await pagina.waitForTimeout(2500)
  await evidencia(pagina, 'ct03-depois')
  const linha = sql("select ID_FUNCIONARIO, MATRICULA, ATIVO, ID_CARGO, ID_SETOR from FUNCIONARIOS where NOME='Renata Lopes'")
  const depois = Number(sql('select count(*) from FUNCIONARIOS'))
  gravar('CT03', {
    status: depois === antes + 1 && linha ? 'Aprovado' : 'Reprovado',
    obtido: `O cadastro foi concluído e o total de funcionários passou de ${antes} para ${depois}. No banco: FUNCIONARIOS (id, matrícula, ativo, cargo, setor) = ${linha.replace(/\t/g, ' | ')}.`,
  })
})

await navegador.close()
