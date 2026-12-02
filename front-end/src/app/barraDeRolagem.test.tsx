import { screen } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { renderizarTela } from '../test/telas'
import { cor, css, razao } from '../test/coresDoCss'

// Pedido do dono (2026-12-02): a barra de rolagem do app fica mais bonita (fina, redonda, nas cores do app).
// Como o contraste do resto da interface (`contraste.test.tsx`), a barra precisa de 3:1 sobre o fundo dela.

/** O texto de dentro das chaves do bloco com este seletor em `index.css`. */
function bloco(seletor: string): string {
  const escapado = seletor.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
  const achado = css.match(new RegExp(`${escapado}\\s*\\{([^}]*)\\}`))
  if (!achado) throw new Error(`bloco ${seletor} não existe em index.css`)
  return achado[1]
}

/** O token de cor (sem `--color-`) que a variável `--rolagem-*` do bloco aponta. */
function tokenDaVariavel(seletor: string, variavel: string): string {
  const achado = bloco(seletor).match(new RegExp(`${variavel}:\\s*var\\(--color-([a-z-]+)\\)`))
  if (!achado) throw new Error(`${variavel} não aponta para um token em ${seletor}`)
  return achado[1]
}

describe('barra de rolagem', () => {
  it('é fina e redonda: Firefox pelo padrão, Chrome e Edge pelo -webkit-scrollbar', () => {
    expect(bloco('*')).toMatch(/scrollbar-width:\s*thin/)
    expect(bloco('*')).toMatch(/scrollbar-color:\s*var\(--rolagem-polegar\)\s+transparent/)
    expect(css).toMatch(/@supports selector\(::-webkit-scrollbar\)/)
    expect(bloco('*::-webkit-scrollbar-thumb')).toMatch(/border-radius:\s*999px/)
    expect(bloco('*::-webkit-scrollbar-thumb')).toMatch(/background-clip:\s*content-box/)
    expect(bloco('*::-webkit-scrollbar-thumb:hover')).toMatch(/var\(--rolagem-polegar-ativo\)/)
  })

  it.each([
    ['superficie', 'polegar'],
    ['pagina', 'polegar'],
    ['superficie', 'ativo'],
  ])('sobre o fundo claro (%s) o polegar (%s) tem pelo menos 3:1', (fundo, qual) => {
    const variavel = qual === 'polegar' ? '--rolagem-polegar' : '--rolagem-polegar-ativo'
    const token = tokenDaVariavel(':root', variavel)
    expect(razao(cor(token), cor(fundo))).toBeGreaterThanOrEqual(3)
  })

  it.each(['--rolagem-polegar', '--rolagem-polegar-ativo'])(
    'no menu escuro %s tem pelo menos 3:1 sobre o fundo do menu',
    (variavel) => {
      const token = tokenDaVariavel("[data-rolagem='escura']", variavel)
      expect(razao(cor(token), cor('primaria'))).toBeGreaterThanOrEqual(3)
    },
  )

  it('o menu lateral escuro usa as cores claras da barra', async () => {
    renderizarTela('/rh/painel')
    const menu = await screen.findByRole('navigation', { name: 'Menu principal' })
    expect(menu.closest('aside')).toHaveAttribute('data-rolagem', 'escura')
  })
})
