import type { ReactNode } from 'react'
import { Logo } from '../../shared/ui/Logo'

/**
 * O cartão estreito das páginas públicas (até 400 px; funciona de 360 px em diante).
 * A logo ocupa a faixa de cima de ponta a ponta, na cor do menu: é clara e a linha de apoio dela
 * ("Automatizando seus recursos humanizados") só fica legível em largura grande.
 */
export function CartaoPublico({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-pagina px-4 py-10">
      <div className="w-full max-w-[400px] overflow-hidden rounded-cartao border border-borda bg-superficie">
        <div className="bg-primaria px-5 py-6">
          <Logo className="mx-auto w-full" />
        </div>
        <div className="p-7">
          <h1 className="mb-6 text-t2 font-bold text-texto">{titulo}</h1>
          {children}
        </div>
      </div>
    </main>
  )
}
