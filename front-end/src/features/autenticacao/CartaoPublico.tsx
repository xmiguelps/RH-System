import type { ReactNode } from 'react'
import { Logo } from '../../shared/ui/Logo'

/** O cartão estreito das páginas públicas (até 400 px; funciona de 360 px em diante). */
export function CartaoPublico({ titulo, children }: { titulo: string; children: ReactNode }) {
  return (
    <main className="flex min-h-screen items-center justify-center bg-pagina px-4 py-10">
      <div className="w-full max-w-[400px] rounded-cartao border border-borda bg-superficie p-7">
        <div className="mb-5 rounded-campo bg-primaria px-6 py-5">
          <Logo className="mx-auto w-44" />
        </div>
        <h1 className="mb-6 text-t2 font-bold text-texto">{titulo}</h1>
        {children}
      </div>
    </main>
  )
}
