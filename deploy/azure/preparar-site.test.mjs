// Testes do preparo do pacote do site (node --test "deploy/azure/*.test.mjs").
import assert from 'node:assert/strict'
import { existsSync, mkdirSync, mkdtempSync, readFileSync, rmSync, writeFileSync } from 'node:fs'
import { tmpdir } from 'node:os'
import path from 'node:path'
import { describe, it } from 'node:test'
import { cabecalhosDoSite, montarPacote } from './preparar-site.mjs'

const CONFIG = {
  navigationFallback: { rewrite: '/index.html', exclude: ['/assets/*'] },
  globalHeaders: {
    'Content-Security-Policy':
      "default-src 'self'; script-src 'self' https://challenges.cloudflare.com; connect-src 'self' https://api.exemplo.test; media-src 'self' https://armazenamento.exemplo.test; base-uri 'self'",
    'Strict-Transport-Security': 'max-age=31536000; includeSubDomains',
    'X-Content-Type-Options': 'nosniff',
  },
}
const DESTINOS = { apiUrl: 'https://minha-api.azurewebsites.net', blobUrl: 'https://minhaconta.blob.core.windows.net' }

describe('cabecalhosDoSite', () => {
  it('troca as URLs de mentira da politica pelas reais e mantem o resto', () => {
    const cab = cabecalhosDoSite(CONFIG, DESTINOS)
    assert.match(cab['Content-Security-Policy'], /connect-src 'self' https:\/\/minha-api\.azurewebsites\.net;/)
    assert.match(cab['Content-Security-Policy'], /media-src 'self' https:\/\/minhaconta\.blob\.core\.windows\.net;/)
    assert.doesNotMatch(cab['Content-Security-Policy'], /exemplo\.test/)
    assert.equal(cab['Strict-Transport-Security'], 'max-age=31536000; includeSubDomains')
    assert.equal(cab['X-Content-Type-Options'], 'nosniff')
  })

  it('aceita as URLs com barra no fim e nao deixa a barra na politica', () => {
    const cab = cabecalhosDoSite(CONFIG, { apiUrl: 'https://minha-api.azurewebsites.net/', blobUrl: DESTINOS.blobUrl + '/' })
    assert.doesNotMatch(cab['Content-Security-Policy'], /azurewebsites\.net\//)
  })

  it('recusa URL que nao e https (a politica so libera https)', () => {
    assert.throws(() => cabecalhosDoSite(CONFIG, { ...DESTINOS, apiUrl: 'http://minha-api.azurewebsites.net' }), /https/)
  })

  it('avisa se o arquivo de configuracao deixou de ter as URLs de mentira (a troca nao teria efeito)', () => {
    const semMarcador = structuredClone(CONFIG)
    semMarcador.globalHeaders['Content-Security-Policy'] = "default-src 'self'"
    assert.throws(() => cabecalhosDoSite(semMarcador, DESTINOS), /api\.exemplo\.test/)
  })
})

describe('montarPacote', () => {
  it('junta o build, os cabecalhos e o servidor numa pasta pronta para o zip', () => {
    const raiz = mkdtempSync(path.join(tmpdir(), 'pacote-'))
    try {
      const dist = path.join(raiz, 'dist')
      mkdirSync(path.join(dist, 'assets'), { recursive: true })
      writeFileSync(path.join(dist, 'index.html'), '<title>RH</title>')
      writeFileSync(path.join(dist, 'assets', 'app.js'), '1')
      writeFileSync(path.join(dist, 'mockServiceWorker.js'), 'mock')
      const saida = path.join(raiz, 'saida')
      montarPacote({ dist, config: CONFIG, saida, ...DESTINOS })

      assert.ok(existsSync(path.join(saida, 'public', 'index.html')))
      assert.ok(existsSync(path.join(saida, 'public', 'assets', 'app.js')))
      assert.ok(!existsSync(path.join(saida, 'public', 'mockServiceWorker.js')), 'o mock nao vai para o ar')
      assert.ok(existsSync(path.join(saida, 'servidor.mjs')))
      const cab = JSON.parse(readFileSync(path.join(saida, 'cabecalhos.json'), 'utf8'))
      assert.match(cab['Content-Security-Policy'], /minha-api\.azurewebsites\.net/)
      const pacote = JSON.parse(readFileSync(path.join(saida, 'package.json'), 'utf8'))
      assert.equal(pacote.scripts.start, 'node servidor.mjs')
      assert.equal(pacote.type, 'module')
    } finally {
      rmSync(raiz, { recursive: true, force: true })
    }
  })

  it('recusa um build sem index.html', () => {
    const raiz = mkdtempSync(path.join(tmpdir(), 'pacote-'))
    try {
      mkdirSync(path.join(raiz, 'dist'))
      assert.throws(() => montarPacote({ dist: path.join(raiz, 'dist'), config: CONFIG, saida: path.join(raiz, 's'), ...DESTINOS }), /index\.html/)
    } finally {
      rmSync(raiz, { recursive: true, force: true })
    }
  })
})
