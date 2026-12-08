import fs from 'node:fs'
import { execFileSync } from 'node:child_process'
import { RAIZ, higienizar } from './comum.mjs'

const DOCKER = 'C:/Program Files/Docker/Docker/resources/bin/docker.exe'
export function sql(consulta) {
  try {
    return execFileSync(DOCKER, ['exec', 'rhfront-mysql-1', 'mysql', '-uroot', '-prh_dev_root', 'rh_system', '--default-character-set=utf8mb4', '-N', '-B', '-e', consulta], { encoding: 'utf8', stdio: ['ignore', 'pipe', 'pipe'] }).trim()
  } catch (e) {
    return 'ERRO: ' + String(e.stderr || e.message).replace(/mysql: \[Warning\][^\n]*\n?/g, '').trim()
  }
}

const ARQ = RAIZ + 'resultados.json'
export function lerResultados() {
  return fs.existsSync(ARQ) ? JSON.parse(fs.readFileSync(ARQ, 'utf8')) : {}
}
export function gravar(id, dados) {
  const r = lerResultados()
  r[id] = { ...dados, executadoEm: new Date().toISOString() }
  fs.writeFileSync(ARQ, JSON.stringify(r, null, 1), 'utf8')
  console.log(`[${id}] ${dados.status}: ${dados.obtido}`)
}

export async function executar(id, fn) {
  if (process.env.SOMENTE && !process.env.SOMENTE.split(',').includes(id)) return
  try {
    await fn()
  } catch (e) {
    gravar(id, { status: 'Bloqueado', obtido: 'A execução não terminou: ' + String(e.message).split('\n')[0].slice(0, 200) })
  }
}

export async function evidencia(pagina, nome) {
  await higienizar(pagina)
  fs.mkdirSync(RAIZ + 'evidencias', { recursive: true })
  await pagina.screenshot({ path: RAIZ + 'evidencias/' + nome + '.png' })
}
