import { createRequire } from 'node:module'
import fs from 'node:fs'
import { fileURLToPath } from 'node:url'

const exigir = createRequire(new URL('../../../front-end/package.json', import.meta.url))
export const { chromium } = exigir('playwright-core')
export const BASE = 'http://localhost:5173'
export const API = 'http://localhost:5000'
export const RAIZ = fileURLToPath(new URL('./', import.meta.url)).replaceAll('\\', '/')
export const SENHA = 'Demo#RH2026'
export const dominio = '@rhsystem-demo.example'

export async function abrir(largura = 1440, altura = 900) {
  let navegador
  for (const canal of ['msedge', 'chrome']) {
    try {
      navegador = await chromium.launch({ channel: canal, headless: true, args: ['--lang=pt-BR'], ignoreDefaultArgs: ['--hide-scrollbars'] })
      break
    } catch {
      /* tenta o proximo */
    }
  }
  const contexto = await navegador.newContext({ viewport: { width: largura, height: altura }, locale: 'pt-BR', timezoneId: 'America/Sao_Paulo' })
  return { navegador, contexto }
}

// O e-mail real do dono do projeto aparece no cadastro dele; nas imagens do documento ele vira o e-mail ficticio.
// O e-mail real do seed (o login do dono) NAO fica escrito aqui: defina EMAIL_REAL_DO_DONO antes de capturar telas.
const REAL = process.env.EMAIL_REAL_DO_DONO
const FICTICIO = 'miguel.passos@rhsystem-demo.example'
export async function higienizar(pagina) {
  if (!REAL) throw new Error('Defina EMAIL_REAL_DO_DONO (o e-mail real do login do dono no seed): sem isso a captura poderia mostrar o e-mail verdadeiro.')
  await pagina.evaluate(
    ([real, ficticio]) => {
      const trocar = (s) => s.split(real).join(ficticio)
      const w = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT)
      for (let n = w.nextNode(); n; n = w.nextNode()) if (n.nodeValue.includes(real)) n.nodeValue = trocar(n.nodeValue)
      document.querySelectorAll('input,textarea').forEach((el) => {
        if (el.value && el.value.includes(real)) {
          const proto = el instanceof HTMLTextAreaElement ? HTMLTextAreaElement.prototype : HTMLInputElement.prototype
          Object.getOwnPropertyDescriptor(proto, 'value').set.call(el, trocar(el.value))
        }
      })
      document.querySelectorAll('[title],[aria-label]').forEach((el) => {
        for (const a of ['title', 'aria-label']) if (el.getAttribute(a)?.includes(real)) el.setAttribute(a, trocar(el.getAttribute(a)))
      })
    },
    [REAL, FICTICIO],
  )
}

export async function entrar(pagina, usuario) {
  await pagina.goto(BASE + '/entrar')
  await pagina.getByLabel('E-mail').fill(usuario.includes('@') ? usuario : usuario + dominio)
  await pagina.getByLabel('Senha').fill(SENHA)
  await pagina.getByRole('button', { name: 'Entrar' }).click()
  await pagina.waitForURL((u) => !u.pathname.startsWith('/entrar'), { timeout: 20000 })
  await pagina.waitForLoadState('networkidle').catch(() => {})
}

export async function sairDaSessao(contexto) {
  await contexto.clearCookies()
  for (const p of contexto.pages()) await p.evaluate(() => { localStorage.clear(); sessionStorage.clear() }).catch(() => {})
}

export async function foto(pagina, arquivo, opcoes = {}) {
  await pagina.waitForLoadState('networkidle').catch(() => {})
  await pagina.waitForTimeout(opcoes.espera ?? 900)
  await higienizar(pagina)
  fs.mkdirSync(RAIZ + 'telas', { recursive: true })
  await pagina.screenshot({ path: RAIZ + 'telas/' + arquivo, fullPage: opcoes.inteira ?? false })
  console.log('foto', arquivo)
}

// Chama a API real com o login de verdade (devolve o token de acesso).
export async function tokenDe(usuario) {
  const r = await fetch(API + '/api/auth/entrar', {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ email: usuario.includes('@') ? usuario : usuario + dominio, senha: SENHA }),
  })
  return { status: r.status, corpo: await r.json().catch(() => null) }
}
