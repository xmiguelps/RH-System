import fs from 'node:fs'
import { sql } from './ct_base.mjs'
import { RAIZ } from './comum.mjs'
const q = "select TABLE_NAME, INDEX_NAME, group_concat(COLUMN_NAME order by SEQ_IN_INDEX separator ',') from information_schema.STATISTICS where TABLE_SCHEMA='rh_system' and NON_UNIQUE=0 and INDEX_NAME<>'PRIMARY' group by TABLE_NAME, INDEX_NAME order by TABLE_NAME, INDEX_NAME"
const saida = sql(q)
if (saida.startsWith('ERRO')) { console.log(saida); process.exit(1) }
const r = {}
for (const linha of saida.split('\n')) {
  const [t, i, c] = linha.split('\t')
  if (t === 'SCHEMA_VERSOES') continue
  ;(r[t] ??= []).push(c.split(','))
}
fs.writeFileSync(RAIZ + 'unicas.json', JSON.stringify(r, null, 1), 'utf8')
console.log('tabelas com unique:', Object.keys(r).length, 'restricoes:', Object.values(r).reduce((a, x) => a + x.length, 0))
console.log(JSON.stringify(r.BENEFICIOS_FUNCIONARIOS), JSON.stringify(r.FORMULARIOS_PARTICIPACOES), JSON.stringify(r.FUNCIONARIOS))
