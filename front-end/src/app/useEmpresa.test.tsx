import { screen, waitFor } from '@testing-library/react'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import { tokenDeAcesso } from '../features/autenticacao/armazenamentoDaSessao'
import { AuthProvider } from '../features/autenticacao/AuthProvider'
import { criarClienteApi } from '../shared/api/clienteApi'
import { servidor } from '../shared/mocks/servidor'
import { renderizarComProvedores } from '../test/renderizar'
import { entrarComo } from '../test/sessao'
import { useEmpresa } from './useEmpresa'

function NomeDaEmpresa() {
  return <p>{useEmpresa() ?? 'sem empresa'}</p>
}

function montar() {
  entrarComo('RH')
  return renderizarComProvedores(
    <AuthProvider cliente={criarClienteApi('https://api.exemplo.test')}>
      <NomeDaEmpresa />
    </AuthProvider>,
  )
}

beforeEach(() => {
  localStorage.clear()
  tokenDeAcesso.definir(null)
})

describe('useEmpresa', () => {
  it('devolve o nome da empresa de obterEmpresa', async () => {
    montar()
    expect(await screen.findByText('Comercial Aurora Ltda')).toBeInTheDocument()
  })

  it('com 404 EMPRESA_NAO_CONFIGURADA devolve null, sem mensagem de erro', async () => {
    let respondeu = false
    servidor.use(
      http.get('*/api/eu/empresa', () => {
        respondeu = true
        return HttpResponse.json(
          { title: 'Empresa não configurada.', status: 404, codigo: 'EMPRESA_NAO_CONFIGURADA' },
          { status: 404, headers: { 'content-type': 'application/problem+json' } },
        )
      }),
    )
    montar()
    await waitFor(() => expect(respondeu).toBe(true))
    expect(await screen.findByText('sem empresa')).toBeInTheDocument()
    expect(screen.queryByRole('alert')).not.toBeInTheDocument()
  })
})
