import { existsSync, readFileSync } from 'node:fs'
import { describe, expect, it } from 'vitest'

// Pedido do dono (2026-12-02): o ícone da aba do navegador deixa de ser o quadrado com "R" e passa a ser
// só a parte "RH" da logo nova.

const html = readFileSync('index.html', 'utf8')

/** O endereço do ícone declarado em `index.html` (`<link rel="icon" ... href="...">`). */
function enderecoDoIcone(): string {
  const achado = html.match(/<link[^>]*rel="icon"[^>]*href="([^"]+)"/)
  if (!achado) throw new Error('index.html não declara <link rel="icon">')
  return achado[1]
}

describe('ícone da aba do navegador', () => {
  it('aponta para um arquivo PNG que existe em public', () => {
    const endereco = enderecoDoIcone()
    expect(endereco).toMatch(/\.png$/)
    expect(html).toMatch(/<link[^>]*rel="icon"[^>]*type="image\/png"/)
    expect(existsSync(`public${endereco}`)).toBe(true)
  })

  it('é um PNG quadrado de pelo menos 64 px (nítido na aba e no atalho)', () => {
    const bytes = readFileSync(`public${enderecoDoIcone()}`)
    expect(bytes.subarray(0, 8).toString('hex')).toBe('89504e470d0a1a0a') // assinatura de PNG
    const largura = bytes.readUInt32BE(16)
    const altura = bytes.readUInt32BE(20)
    expect(largura).toBe(altura)
    expect(largura).toBeGreaterThanOrEqual(64)
  })
})
