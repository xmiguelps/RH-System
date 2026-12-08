import { tokenDe, API } from './comum.mjs'
const { corpo } = await tokenDe('helena.martins')
const pdf = () => new File(['%PDF-1.4 teste'], 'lucas-set.pdf', { type: 'application/pdf' })
async function enviar(comoBlob, mes) {
  const f = new FormData()
  f.append('mes', String(mes)); f.append('ano', '2026'); f.append('tipo', 'MENSAL')
  const itens = JSON.stringify([{ funcionarioId: 4, nomeDoArquivo: 'lucas-set.pdf' }])
  f.append('itens', comoBlob ? new Blob([itens], { type: 'application/json' }) : itens)
  f.append('arquivos', pdf())
  const r = await fetch(API + '/api/rh/holerites/lote', { method: 'POST', headers: { authorization: 'Bearer ' + corpo.tokenDeAcesso }, body: f })
  return r.status + ' ' + (await r.text()).slice(0, 260)
}
console.log('Blob   :', await enviar(true, 9))
console.log('Texto  :', await enviar(false, 9))
