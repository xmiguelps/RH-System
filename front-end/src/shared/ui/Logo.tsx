import logo from '../../assets/logo-rh-system.png'
import { cn } from './estilo'

/** A marca do RH System (o monograma RH, o nome e a linha de apoio). Feita para fundo escuro (a cor do menu). */
export function Logo({ className }: { className?: string }) {
  return <img src={logo} alt="RH System" className={cn('h-auto', className)} />
}
