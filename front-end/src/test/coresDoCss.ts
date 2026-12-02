import { readFileSync } from 'node:fs'

/** O `index.css` lido uma vez; os testes de cor e de rolagem conferem o que está nele. */
export const css = readFileSync('src/index.css', 'utf8')

const cores = new Map<string, string>()
for (const achado of css.matchAll(/--color-([a-z-]+):\s*(#[0-9a-f]{6});/g)) {
  cores.set(achado[1], achado[2])
}

/** O nome de um token de cor (sem `--color-`) existe em `index.css`? */
export function ehCor(nome: string): boolean {
  return cores.has(nome)
}

/** O valor hexadecimal do token `--color-<nome>`. */
export function cor(nome: string): string {
  const valor = cores.get(nome)
  if (!valor) throw new Error(`token --color-${nome} não existe em index.css`)
  return valor
}

function luminancia(hex: string): number {
  const [r, g, b] = [1, 3, 5].map((inicio) => {
    const canal = parseInt(hex.slice(inicio, inicio + 2), 16) / 255
    return canal <= 0.03928 ? canal / 12.92 : ((canal + 0.055) / 1.055) ** 2.4
  })
  return 0.2126 * r + 0.7152 * g + 0.0722 * b
}

/** A razão de contraste da WCAG entre duas cores hexadecimais. */
export function razao(a: string, b: string): number {
  const [maior, menor] = [luminancia(a), luminancia(b)].sort((x, y) => y - x)
  return (maior + 0.05) / (menor + 0.05)
}
