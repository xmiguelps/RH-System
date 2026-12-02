import { NavLink } from 'react-router'
import logo from '../assets/logo-rh-system.png'
import { useAuth } from '../features/autenticacao/useAuth'
import { Bolinha } from '../shared/ui/Bolinha'
import { cn } from '../shared/ui/estilo'
import { menuVisivel } from './menu'
import { RodapeDoMenu } from './RodapeDoMenu'
import { caminhosDasRotas } from './tabelaDeRotas'
import { useContadoresDoMenu } from './useContadoresDoMenu'

export function MenuLateral({ caminhosExistentes }: { caminhosExistentes?: ReadonlySet<string> }) {
  const { usuario } = useAuth()
  const perfil = usuario?.perfil ?? 'Funcionario'
  const contadores = useContadoresDoMenu(perfil)
  const grupos = usuario ? menuVisivel(perfil, caminhosExistentes ?? caminhosDasRotas()) : []

  return (
    <aside
      data-rolagem="escura"
      className="flex h-screen w-menu shrink-0 flex-col border-r border-menu-borda bg-primaria text-menu-texto"
    >
      <div className="px-6 pt-6 pb-4">
        <img src={logo} alt="RH System" className="h-auto w-full" />
      </div>
      <nav aria-label="Menu principal" className="flex-1 overflow-y-auto px-[14px] pb-4">
        {grupos.map((grupo) => (
          <div key={grupo.rotulo} className="mt-5">
            <p className="px-3 pb-2 text-mini text-menu-rotulo">{grupo.rotulo}</p>
            <ul className="flex flex-col gap-[2.5px]">
              {grupo.itens.map((item) => (
                <li key={item.caminho}>
                  <NavLink
                    to={item.caminho}
                    className={({ isActive }) =>
                      cn(
                        'flex h-11 items-center justify-between rounded-campo px-3 text-corpo font-medium text-menu-texto hover:bg-primaria-suave focus-visible:outline-2 focus-visible:outline-primaria-clara',
                        isActive && 'bg-primaria-ativa',
                      )
                    }
                  >
                    {item.rotulo}
                    {item.contador && <Bolinha valor={contadores[item.contador]} />}
                  </NavLink>
                </li>
              ))}
            </ul>
          </div>
        ))}
      </nav>
      <RodapeDoMenu />
    </aside>
  )
}
