// Servidor do site no Azure App Service (Node, Linux). Sem dependencias: so o node.
//
// Por que existe: o Azure Static Web Apps (onde o site iria) nao existe nas regioes que a assinatura de
// estudante permite. O site (a pasta `dist` do front-end) roda entao como um app Node pequeno no mesmo
// plano da API. Este servidor entrega os arquivos com os cabecalhos de seguranca do
// `front-end/public/staticwebapp.config.json` (CSP, HSTS...) e faz a navegacao do React: uma rota sem
// extensao cai no index.html; um arquivo com extensao que nao existe da 404.
import { createReadStream, existsSync, readFileSync, statSync } from 'node:fs'
import http from 'node:http'
import path from 'node:path'
import { fileURLToPath } from 'node:url'

const TIPOS = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript; charset=utf-8',
  '.mjs': 'text/javascript; charset=utf-8',
  '.css': 'text/css; charset=utf-8',
  '.json': 'application/json; charset=utf-8',
  '.map': 'application/json; charset=utf-8',
  '.svg': 'image/svg+xml',
  '.png': 'image/png',
  '.jpg': 'image/jpeg',
  '.jpeg': 'image/jpeg',
  '.ico': 'image/x-icon',
  '.woff': 'font/woff',
  '.woff2': 'font/woff2',
  '.txt': 'text/plain; charset=utf-8',
  '.webmanifest': 'application/manifest+json',
}

/** O arquivo (e so arquivo) que o caminho pede, sempre dentro de `pasta`; `null` se nao existe ou foge da pasta. */
function arquivoDoCaminho(pasta, caminhoDaUrl) {
  let decodificado
  try {
    decodificado = decodeURIComponent(caminhoDaUrl)
  } catch {
    return null
  }
  if (decodificado.includes('\0')) return null
  const alvo = path.resolve(pasta, '.' + decodificado)
  if (alvo !== pasta && !alvo.startsWith(pasta + path.sep)) return null
  if (!existsSync(alvo) || !statSync(alvo).isFile()) return null
  return alvo
}

/**
 * @param {{ pasta: string, cabecalhos: Record<string, string> }} opcoes
 * `pasta`: onde esta o build do front (index.html e assets/). `cabecalhos`: vao em TODA resposta.
 */
export function criarServidor({ pasta, cabecalhos }) {
  const raiz = path.resolve(pasta)
  const indice = path.join(raiz, 'index.html')

  return http.createServer((req, res) => {
    for (const [nome, valor] of Object.entries(cabecalhos)) res.setHeader(nome, valor)

    if (req.method !== 'GET' && req.method !== 'HEAD') {
      res.statusCode = 405
      res.setHeader('Allow', 'GET, HEAD')
      res.end()
      return
    }

    const { pathname } = new URL(req.url ?? '/', 'http://localhost')
    let arquivo = arquivoDoCaminho(raiz, pathname)
    if (!arquivo && path.extname(pathname) === '' && existsSync(indice)) arquivo = indice
    if (!arquivo) {
      res.statusCode = 404
      res.setHeader('Content-Type', 'text/plain; charset=utf-8')
      res.end('Nao encontrado')
      return
    }

    const imutavel = arquivo.startsWith(path.join(raiz, 'assets') + path.sep)
    res.statusCode = 200
    res.setHeader('Content-Type', TIPOS[path.extname(arquivo).toLowerCase()] ?? 'application/octet-stream')
    res.setHeader('Content-Length', statSync(arquivo).size)
    res.setHeader('Cache-Control', imutavel ? 'public, max-age=31536000, immutable' : 'no-cache')
    if (req.method === 'HEAD') {
      res.end()
      return
    }
    createReadStream(arquivo).pipe(res)
  })
}

// Executado direto (`node servidor.mjs`, como o App Service faz com `npm start`): le `cabecalhos.json` e
// serve `./public` na porta que o App Service manda em PORT (8080 se faltar).
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  const aqui = path.dirname(fileURLToPath(import.meta.url))
  const cabecalhos = JSON.parse(readFileSync(path.join(aqui, 'cabecalhos.json'), 'utf8'))
  const porta = Number(process.env.PORT ?? 8080)
  criarServidor({ pasta: path.join(aqui, 'public'), cabecalhos }).listen(porta, '0.0.0.0', () => {
    console.log(`Site no ar na porta ${porta}`)
  })
}
