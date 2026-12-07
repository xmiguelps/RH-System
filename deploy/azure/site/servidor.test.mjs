// Testes do servidor do site (node --test deploy/azure). Sem dependencias: so o node.
import assert from 'node:assert/strict'
import { mkdtempSync, mkdirSync, writeFileSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { after, before, describe, it } from 'node:test'
import { criarServidor } from './servidor.mjs'

const CABECALHOS = {
  'Content-Security-Policy': "default-src 'self'",
  'X-Content-Type-Options': 'nosniff',
}

describe('servidor do site', () => {
  let raiz
  let servidor
  let base

  before(async () => {
    raiz = mkdtempSync(path.join(tmpdir(), 'site-'))
    const pasta = path.join(raiz, 'public')
    mkdirSync(path.join(pasta, 'assets'), { recursive: true })
    writeFileSync(path.join(pasta, 'index.html'), '<!doctype html><title>RH</title>')
    writeFileSync(path.join(pasta, 'assets', 'app-123.js'), 'console.log(1)')
    writeFileSync(path.join(pasta, 'favicon.png'), Buffer.from([0x89, 0x50, 0x4e, 0x47]))
    writeFileSync(path.join(raiz, 'segredo.txt'), 'nao pode vazar')
    servidor = criarServidor({ pasta, cabecalhos: CABECALHOS })
    await new Promise((ok) => servidor.listen(0, '127.0.0.1', ok))
    base = `http://127.0.0.1:${servidor.address().port}`
  })

  after(async () => {
    await new Promise((ok) => servidor.close(ok))
    rmSync(raiz, { recursive: true, force: true })
  })

  it('entrega um arquivo existente com o tipo certo e os cabecalhos de seguranca', async () => {
    const r = await fetch(`${base}/favicon.png`)
    assert.equal(r.status, 200)
    assert.equal(r.headers.get('content-type'), 'image/png')
    assert.equal(r.headers.get('content-security-policy'), "default-src 'self'")
    assert.equal(r.headers.get('x-content-type-options'), 'nosniff')
  })

  it('uma rota do React (sem extensao) cai no index.html com status 200', async () => {
    const r = await fetch(`${base}/rh/colaboradores/12`)
    assert.equal(r.status, 200)
    assert.match(r.headers.get('content-type'), /^text\/html/)
    assert.match(await r.text(), /<title>RH<\/title>/)
    assert.equal(r.headers.get('content-security-policy'), "default-src 'self'")
  })

  it('arquivo com extensao que nao existe da 404 (nao devolve o index.html)', async () => {
    const r = await fetch(`${base}/assets/nao-existe.js`)
    assert.equal(r.status, 404)
    assert.equal(r.headers.get('x-content-type-options'), 'nosniff')
  })

  it('nao sai da pasta publica (../ nem %2e%2e)', async () => {
    for (const caminho of ['/../segredo.txt', '/%2e%2e/segredo.txt', '/..%2fsegredo.txt']) {
      const r = await fetch(`${base}${caminho}`)
      assert.notEqual(await r.text(), 'nao pode vazar', caminho)
    }
  })

  it('so aceita GET e HEAD', async () => {
    const r = await fetch(`${base}/`, { method: 'POST' })
    assert.equal(r.status, 405)
    assert.equal(r.headers.get('allow'), 'GET, HEAD')
    const h = await fetch(`${base}/`, { method: 'HEAD' })
    assert.equal(h.status, 200)
  })

  it('os arquivos com hash em /assets/ ficam em cache e o index.html nao', async () => {
    const asset = await fetch(`${base}/assets/app-123.js`)
    assert.equal(asset.status, 200)
    assert.equal(asset.headers.get('cache-control'), 'public, max-age=31536000, immutable')
    const index = await fetch(`${base}/`)
    assert.equal(index.headers.get('cache-control'), 'no-cache')
  })
})
