import { render } from '@testing-library/react'
import { describe, expect, it } from 'vitest'
import { Bolinha } from '../shared/ui/Bolinha'
import { cor, ehCor, razao } from '../test/coresDoCss'

// Decisão do dono (2026-11-18, `D-V-contraste`): as cores abaixo do mínimo da WCAG 2.1 AA foram escurecidas.
// Texto precisa de 4,5:1; a borda de um campo (componente de interface) precisa de 3:1.

describe('contraste das cores (WCAG 2.1 AA)', () => {
  const textosSobreFundos: [string, string][] = [
    ['primaria-media', 'pagina'],
    ['primaria-media', 'superficie'],
    ['primaria-media', 'superficie-suave'],
    ['primaria-media', 'superficie-destaque'],
    ['primaria-media', 'sucesso-fundo'],
    ['primaria-media', 'neutro-fundo'],
    ['menu-texto', 'primaria-media'],
  ]

  it.each(textosSobreFundos)('o texto %s sobre %s tem pelo menos 4,5:1', (texto, fundo) => {
    expect(razao(cor(texto), cor(fundo))).toBeGreaterThanOrEqual(4.5)
  })

  it.each(['superficie', 'pagina'])('a borda dos campos tem pelo menos 3:1 sobre %s', (fundo) => {
    expect(razao(cor('borda-campo'), cor(fundo))).toBeGreaterThanOrEqual(3)
  })

  it('o número da Bolinha do menu tem pelo menos 4,5:1 sobre o fundo dela', () => {
    const { container } = render(<Bolinha valor={4} />)
    const classes = (container.firstElementChild?.className ?? '').split(/\s+/)
    const fundo = classes.find((c) => c.startsWith('bg-') && ehCor(c.slice(3)))
    const texto = classes.find((c) => c.startsWith('text-') && ehCor(c.slice(5)))
    expect(fundo).toBeDefined()
    expect(texto).toBeDefined()
    expect(razao(cor(texto!.slice(5)), cor(fundo!.slice(3)))).toBeGreaterThanOrEqual(4.5)
  })
})
