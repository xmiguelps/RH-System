import { abrir, entrar, sairDaSessao, foto, BASE } from './comum.mjs'

const { navegador, contexto } = await abrir(1440, 900)
const pagina = await contexto.newPage()

async function ir(rota, arquivo, opcoes) {
  try {
    await pagina.goto(BASE + rota)
    await foto(pagina, arquivo, opcoes)
  } catch (e) {
    console.log('FALHOU', arquivo, String(e).slice(0, 120))
  }
}

// 1. tela de login (sem sessao)
await pagina.goto(BASE + '/entrar')
await foto(pagina, '01-login.png')

// 2. RH
await entrar(pagina, 'helena.martins')
await foto(pagina, '02-painel-rh.png', { espera: 1500 })
await ir('/rh/colaboradores', '03-colaboradores.png')
try {
  await pagina.goto(BASE + '/rh/colaboradores')
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await pagina.getByText('Lucas Pereira').first().click()
  await pagina.waitForURL(/colaboradores\/\d+/, { timeout: 10000 })
  await foto(pagina, '04-ficha-colaborador.png', { espera: 1500 })
  console.log('ficha url', pagina.url())
  for (const aba of ['Ponto', 'Férias', 'Holerites']) {
    const alvo = pagina.getByRole('tab', { name: aba }).first()
    if (await alvo.count()) { await alvo.click(); await foto(pagina, `04-ficha-${aba.toLowerCase().replace('é', 'e')}.png`, { espera: 1200 }) }
  }
} catch (e) {
  console.log('FALHOU ficha', String(e).slice(0, 160))
}
await ir('/rh/colaboradores/novo', '05-cadastrar-colaborador.png')
await ir('/rh/ponto-e-feriados', '06-rh-ponto-e-feriados.png')
await ir('/rh/treinamentos', '07-rh-treinamentos.png')
await ir('/rh/formularios', '08-rh-formularios.png')
await ir('/rh/avisos', '09-rh-avisos.png')
await ir('/rh/advertencias', '10-rh-advertencias.png')
await ir('/rh/cadastros/cargos', '11-rh-cadastros.png')
await ir('/rh/auditoria', '12-rh-auditoria.png')
await ir('/rh/pedidos-de-beneficios', '13-rh-pedidos-beneficios.png')

// 3. gestor
await sairDaSessao(contexto)
await entrar(pagina, 'rafael.costa')
await ir('/gestor/equipe', '20-gestor-painel-equipe.png', { espera: 1500 })
await ir('/gestor/ponto-da-equipe', '21-gestor-ponto-equipe.png')

// 4. funcionario
await sairDaSessao(contexto)
await entrar(pagina, 'lucas.pereira')
await foto(pagina, '30-func-inicio.png', { espera: 1500 })
await ir('/eu/meu-ponto', '31-func-meu-ponto.png', { espera: 1500 })
await ir('/eu/treinamentos', '32-func-treinamentos.png')
await ir('/eu/formularios', '33-func-formularios.png')
await ir('/eu/beneficios', '34-func-beneficios.png')
await ir('/eu/holerites', '35-func-holerites.png')
await ir('/eu/avisos', '36-func-avisos.png')
await ir('/eu/ferias', '37-func-ferias.png')
await ir('/eu/advertencias', '38-func-advertencias.png')
await ir('/eu/meus-documentos', '39-func-documentos.png')
await navegador.close()
