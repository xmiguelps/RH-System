// Monta a pasta do site para o Azure App Service (Node, Linux): o build do front (`front-end/dist`), os
// cabecalhos de seguranca de `front-end/public/staticwebapp.config.json` com as URLs REAIS no lugar das de
// mentira, e o servidor (`site/servidor.mjs`). Depois e so zipar a pasta e publicar (ver docs/azure).
//
//   node deploy/azure/preparar-site.mjs --api https://<api>.azurewebsites.net --blob https://<conta>.blob.core.windows.net
//
// Por que trocar aqui e nao no arquivo: `staticwebapp.config.json` e travado por teste do front e traz URLs
// de mentira (`api.exemplo.test`, `armazenamento.exemplo.test`); cada ambiente tem as suas URLs.
import { cpSync, existsSync, mkdirSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const AQUI = path.dirname(fileURLToPath(import.meta.url))
const RAIZ = path.resolve(AQUI, '..', '..')
const MARCADOR_API = 'https://api.exemplo.test'
const MARCADOR_BLOB = 'https://armazenamento.exemplo.test'

function origemHttps(url, nome) {
  const u = new URL(url)
  if (u.protocol !== 'https:') throw new Error(`${nome}: a politica de seguranca so libera https (recebi ${u.protocol}//)`)
  return u.origin
}

/** Os cabecalhos de `globalHeaders`, com as URLs de mentira da CSP trocadas pelas reais. */
export function cabecalhosDoSite(config, { apiUrl, blobUrl }) {
  const api = origemHttps(apiUrl, 'apiUrl')
  const blob = origemHttps(blobUrl, 'blobUrl')
  const cabecalhos = { ...config.globalHeaders }
  let csp = cabecalhos['Content-Security-Policy'] ?? ''
  for (const marcador of [MARCADOR_API, MARCADOR_BLOB]) {
    if (!csp.includes(marcador)) {
      throw new Error(`a politica de seguranca nao traz ${marcador.replace('https://', '')}: a troca nao teria efeito, confira staticwebapp.config.json`)
    }
  }
  csp = csp.replaceAll(MARCADOR_API, api).replaceAll(MARCADOR_BLOB, blob)
  cabecalhos['Content-Security-Policy'] = csp
  return cabecalhos
}

/** Cria `saida/` com public/ (o build), cabecalhos.json, servidor.mjs e package.json. */
export function montarPacote({ dist, config, saida, apiUrl, blobUrl }) {
  if (!existsSync(path.join(dist, 'index.html'))) throw new Error(`${dist} nao tem index.html: rode "npm --prefix front-end run build" antes`)
  const cabecalhos = cabecalhosDoSite(config, { apiUrl, blobUrl })
  rmSync(saida, { recursive: true, force: true })
  mkdirSync(saida, { recursive: true })
  cpSync(dist, path.join(saida, 'public'), { recursive: true, filter: (origem) => path.basename(origem) !== 'mockServiceWorker.js' })
  cpSync(path.join(AQUI, 'site', 'servidor.mjs'), path.join(saida, 'servidor.mjs'))
  writeFileSync(path.join(saida, 'cabecalhos.json'), JSON.stringify(cabecalhos, null, 2) + '\n')
  writeFileSync(
    path.join(saida, 'package.json'),
    JSON.stringify({ name: 'rh-system-site', private: true, type: 'module', scripts: { start: 'node servidor.mjs' }, engines: { node: '>=22' } }, null, 2) + '\n',
  )
}

function argumento(nome) {
  const i = process.argv.indexOf(`--${nome}`)
  return i >= 0 ? process.argv[i + 1] : undefined
}

if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const apiUrl = argumento('api')
  const blobUrl = argumento('blob')
  if (!apiUrl || !blobUrl) {
    console.error('uso: node deploy/azure/preparar-site.mjs --api https://<api>.azurewebsites.net --blob https://<conta>.blob.core.windows.net [--saida <pasta>]')
    process.exit(2)
  }
  const saida = path.resolve(argumento('saida') ?? path.join(AQUI, '.saida', 'site'))
  const config = JSON.parse(readFileSync(path.join(RAIZ, 'front-end', 'public', 'staticwebapp.config.json'), 'utf8'))
  montarPacote({ dist: path.join(RAIZ, 'front-end', 'dist'), config, saida, apiUrl, blobUrl })
  console.log(`Pacote do site pronto em ${saida}`)
}
