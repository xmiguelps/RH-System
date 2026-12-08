import { API, tokenDe } from './comum.mjs'
const { corpo } = await tokenDe('diego.farias')
const h = { 'content-type': 'application/json', authorization: 'Bearer ' + corpo.tokenDeAcesso }
const hoje = await (await fetch(API + '/api/eu/ponto/hoje', { headers: h })).json()
console.log(Object.keys(hoje), JSON.stringify(hoje.proximaMarcacao))
let tipo = (hoje.proximaMarcacao ?? {}).tipo
const medidas = []
for (let i = 0; i < 3 && tipo; i++) {
  const ini = performance.now()
  const r = await fetch(API + '/api/eu/ponto/marcacoes', { method: 'POST', headers: h, body: JSON.stringify({ tipoEsperado: tipo }) })
  const ms = Math.round(performance.now() - ini)
  const txt = await r.text()
  console.log(tipo, r.status, ms + ' ms', txt.slice(0, 100))
  medidas.push(ms)
  const h2 = await (await fetch(API + '/api/eu/ponto/hoje', { headers: h })).json()
  tipo = (h2.proximaMarcacao ?? {}).tipo
}
console.log(medidas)
