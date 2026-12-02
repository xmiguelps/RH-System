import { screen, waitFor } from '@testing-library/react'
import userEvent from '@testing-library/user-event'
import { http, HttpResponse } from 'msw'
import { beforeEach, describe, expect, it } from 'vitest'
import { exemplos } from '../../shared/mocks/gerado/handlers'
import { servidor } from '../../shared/mocks/servidor'
import { renderizarApp } from '../../test/renderizarApp'
import { tokenDeAcesso } from './armazenamentoDaSessao'

function problema(status: number, title: string, detail?: string) {
  return HttpResponse.json(
    { title, status, ...(detail ? { detail } : {}) },
    { status, headers: { 'content-type': 'application/problem+json' } },
  )
}

async function preencherEEntrar(senha = 'Senha#Forte123') {
  const usuario = userEvent.setup()
  await usuario.type(screen.getByLabelText('E-mail'), 'ana.souza@empresa.com.br')
  await usuario.type(screen.getByLabelText('Senha'), senha)
  await usuario.click(screen.getByRole('button', { name: 'Entrar' }))
  return usuario
}

beforeEach(() => {
  localStorage.clear()
  tokenDeAcesso.definir(null)
})

describe('PaginaEntrar', () => {
  it('PaginaEntrar mostra a logo no lugar do R com o nome, e o titulo Entrar', () => {
    renderizarApp()
    expect(screen.getByRole('img', { name: 'RH System' })).toBeInTheDocument()
    expect(screen.getByRole('heading', { name: 'Entrar' })).toBeInTheDocument()
    expect(screen.queryByText('R')).not.toBeInTheDocument()
    expect(screen.queryByText('RH-System')).not.toBeInTheDocument()
  })

  it.each([
    [401, 'E-mail ou senha inválidos.'],
    [403, 'Seu acesso está desativado. Fale com o RH.'],
    [400, 'Preencha o e-mail e a senha.'],
    [429, 'Muitas tentativas. Aguarde um minuto e tente de novo.'],
    [500, 'Erro no servidor. Tente novamente em instantes.'],
  ])('PaginaEntrar mostra a mensagem certa para %i', async (status, mensagem) => {
    servidor.use(http.post('*/api/auth/entrar', () => problema(status, 'Titulo do servidor.')))
    renderizarApp()
    await preencherEEntrar()
    expect(await screen.findByRole('alert')).toHaveTextContent(mensagem)
  })

  it('PaginaEntrar mostra a mensagem certa para falha de rede', async () => {
    servidor.use(http.post('*/api/auth/entrar', () => HttpResponse.error()))
    renderizarApp()
    await preencherEEntrar()
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Não foi possível conectar. Tente novamente.',
    )
  })

  it('PaginaEntrar no 403 de perfil nao configurado mostra o detail do contrato', async () => {
    const detail = 'Seu perfil de acesso não está configurado. Fale com o RH.'
    servidor.use(http.post('*/api/auth/entrar', () => problema(403, 'Acesso negado.', detail)))
    renderizarApp()
    await preencherEEntrar()
    expect(await screen.findByRole('alert')).toHaveTextContent(detail)
  })

  it('PaginaEntrar com campos vazios mostra a mensagem e nao chama a API', async () => {
    let chamadas = 0
    servidor.use(
      http.post('*/api/auth/entrar', () => {
        chamadas += 1
        return HttpResponse.json(exemplos.entrar.corpo as Record<string, unknown>)
      }),
    )
    renderizarApp()
    await userEvent.setup().click(screen.getByRole('button', { name: 'Entrar' }))
    expect(await screen.findByRole('alert')).toHaveTextContent('Preencha o e-mail e a senha.')
    expect(chamadas).toBe(0)
  })

  it('PaginaEntrar no 429 com Retry-After diz quanto esperar', async () => {
    servidor.use(
      http.post('*/api/auth/entrar', () =>
        HttpResponse.json(
          { title: 'Muitas tentativas.', status: 429 },
          {
            status: 429,
            headers: { 'content-type': 'application/problem+json', 'retry-after': '45' },
          },
        ),
      ),
    )
    renderizarApp()
    await preencherEEntrar()
    expect(await screen.findByRole('alert')).toHaveTextContent(
      'Muitas tentativas. Aguarde 45 segundos e tente de novo.',
    )
  })

  it('PaginaEntrar com o erro mostrado liga a mensagem aos dois campos (aria-invalid e aria-describedby) e a leva ao leitor de tela', async () => {
    servidor.use(http.post('*/api/auth/entrar', () => problema(401, 'Credenciais.')))
    renderizarApp()
    const usuario = await preencherEEntrar()
    const alerta = await screen.findByRole('alert')
    for (const campo of [screen.getByLabelText('E-mail'), screen.getByLabelText('Senha')]) {
      expect(campo).toHaveAttribute('aria-invalid', 'true')
      expect(campo).toHaveAttribute('aria-describedby', alerta.id)
    }
    expect(alerta.id).not.toBe('')
    await usuario.type(screen.getByLabelText('Senha'), 'x')
    expect(screen.getByLabelText('Senha')).toHaveAttribute('aria-invalid', 'true')
  })

  it('PaginaEntrar desabilita o botao enquanto envia', async () => {
    let liberar: () => void = () => {}
    const espera = new Promise<void>((resolver) => {
      liberar = resolver
    })
    servidor.use(
      http.post('*/api/auth/entrar', async () => {
        await espera
        return problema(401, 'Não autenticado.')
      }),
    )
    renderizarApp()
    await preencherEEntrar()
    await waitFor(() => expect(screen.getByRole('button', { name: 'Entrar' })).toBeDisabled())
    liberar()
    expect(await screen.findByRole('alert')).toHaveTextContent('E-mail ou senha inválidos.')
    expect(screen.getByRole('button', { name: 'Entrar' })).toBeEnabled()
  })

  it('PaginaEntrar envia a senha exatamente como digitada (espacos nas pontas contam)', async () => {
    let corpo: { senha?: string } = {}
    servidor.use(
      http.post('*/api/auth/entrar', async ({ request }) => {
        corpo = (await request.json()) as { senha?: string }
        return problema(401, 'Não autenticado.')
      }),
    )
    renderizarApp()
    await preencherEEntrar(' Senha#Forte123 ')
    await screen.findByRole('alert')
    expect(corpo.senha).toBe(' Senha#Forte123 ')
  })

  it('PaginaEntrar com clique duplo em Entrar envia uma unica requisicao', async () => {
    let chamadas = 0
    servidor.use(
      http.post('*/api/auth/entrar', async () => {
        chamadas += 1
        await new Promise((resolver) => setTimeout(resolver, 30))
        return problema(401, 'Não autenticado.')
      }),
    )
    renderizarApp()
    const usuario = userEvent.setup()
    await usuario.type(screen.getByLabelText('E-mail'), 'ana.souza@empresa.com.br')
    await usuario.type(screen.getByLabelText('Senha'), 'Senha#Forte123')
    await usuario.dblClick(screen.getByRole('button', { name: 'Entrar' }))
    await screen.findByRole('alert')
    expect(chamadas).toBe(1)
  })

  it('PaginaEntrar com sucesso troca o login pelo shell', async () => {
    renderizarApp()
    await preencherEEntrar()
    expect(await screen.findByRole('img', { name: 'RH System' })).toBeInTheDocument()
    expect(screen.queryByLabelText('Senha')).not.toBeInTheDocument()
  })
})
