"""Gera uma pagina HTML (Mermaid) por modulo do modelo fisico, a partir do esquema lido dos scripts."""
import json
from pathlib import Path

AQUI = Path(__file__).parent
dados = json.loads((AQUI / 'esquema.json').read_text(encoding='utf-8'))
esq, modulos = dados['esquema'], dados['modulos']
(AQUI / 'figs').mkdir(exist_ok=True)


DIAGRAMAS = [
    ('Estrutura organizacional', ['CARGOS', 'NIVEIS_DE_ACESSO', 'SETORES', 'GESTORES', 'FUNCIONARIOS', 'FUNCIONARIOS_DETALHES', 'FUNCIONARIOS_DOCUMENTOS'], []),
    ('Contas de acesso e cadastro complementar', ['USUARIOS', 'USUARIOS_TOKENS_SENHA', 'REFRESH_TOKENS', 'DEPENDENTES', 'DESLIGAMENTOS_AGENDADOS'], ['FUNCIONARIOS', 'BENEFICIOS_FUNCIONARIOS']),
    ('Jornada de trabalho', ['PONTOS', 'PONTOS_MARCACOES', 'PONTOS_MANUTENCOES', 'PONTOS_MANUTENCOES_ITENS', 'BANCOS_HORAS'], ['FUNCIONARIOS']),
    ('Férias, feriados e atestados', ['FERIAS', 'FERIADOS', 'ATESTADOS'], ['FUNCIONARIOS', 'GESTORES']),
    ('Treinamentos e certificados', ['TREINAMENTOS', 'TREINAMENTOS_MODULOS', 'TREINAMENTOS_MODULOS_PROGRESSO', 'TREINAMENTOS_FUNCIONARIOS', 'TREINAMENTOS_CERTIFICADOS', 'TREINAMENTOS_PUBLICO'], ['FUNCIONARIOS', 'SETORES']),
    ('Formulários: perguntas e respostas', ['FORMULARIOS', 'FORMULARIOS_PERGUNTAS', 'FORMULARIOS_PERGUNTAS_ALTERNATIVAS', 'FORMULARIOS_RESPOSTAS', 'FORMULARIOS_CANDIDATOS'], ['FUNCIONARIOS']),
    ('Formulários: destinatários e participações', ['FORMULARIOS_DESTINATARIOS', 'FORMULARIOS_PARTICIPACOES'], ['FORMULARIOS', 'FUNCIONARIOS', 'SETORES']),
    ('Benefícios e pagamento', ['BENEFICIOS', 'BENEFICIOS_FUNCIONARIOS', 'TRAJETOS_VALE_TRANSPORTE', 'PAGAMENTOS_EXCECOES', 'HOLERITES'], ['FUNCIONARIOS']),
    ('Avisos e advertências', ['AVISOS', 'AVISOS_VISUALIZACOES', 'ADVERTENCIAS'], ['FUNCIONARIOS', 'GESTORES']),
    ('Apoio e auditoria', ['AUDITORIA_EVENTOS', 'AUDITORIA_MUDANCAS', 'SEQUENCIAS', 'TAREFAS_AGENDADAS', 'FILA_EMAILS', 'IMPORTACOES', 'CONFIGURACOES_EMPRESA'], ['FUNCIONARIOS']),
]
cobertas = {t for _, ts, _ in DIAGRAMAS for t in ts}
assert cobertas == set(esq), sorted(set(esq) ^ cobertas)
meta = []
for i, (titulo, tabelas, stubs) in enumerate(DIAGRAMAS, 1):
    todas = set(tabelas) | set(stubs)
    linhas = ['erDiagram'] + (['    direction LR'] if i in (2, 5, 10) else [])
    for nome in sorted(todas):
        t = esq[nome]
        fkcols = {c.strip().strip('`') for cols, _, _ in t['fks'] for c in cols.split(',')}
        linhas.append(f'    {nome} {{')
        for c in t['colunas']:
            n = c['nome']
            if nome in stubs and n not in t['pks']:
                continue
            if n in t['pks'] or n in fkcols:
                tipo = c['tipo'].replace(',', '_').replace('(', '_').replace(')', '')
                linhas.append(f"        {tipo} {n} {'PK' if n in t['pks'] else 'FK'}")
        linhas.append('    }')
    rel = set()
    for nome in tabelas:
        for cols, pai, _ in esq[nome]['fks']:
            if pai in todas:
                col = next(c for c in esq[nome]['colunas'] if c['nome'] == cols.split(',')[0].strip().strip('`'))
                rel.add((pai, nome, not col['nulo']))
    # dois filhos distintos podem apontar para o mesmo pai por colunas diferentes: uma linha por par/obrigatoriedade
    for pai, filho, obrig in sorted(rel):
        linhas.append(f"    {pai} {'||--o{' if obrig else '|o--o{'} {filho} : \" \"")
    codigo = chr(10).join(linhas)
    (AQUI / 'figs' / f'd{i:02d}.mmd').write_text(codigo, encoding='utf-8')
    html = f"""<!doctype html><html><head><meta charset="utf-8"><style>body{{margin:0;background:#fff;font-family:Arial,sans-serif}}
#alvo{{display:inline-block;padding:12px;background:#fff}}</style></head><body><div id="alvo"><pre class="mermaid">{codigo}</pre></div>
<script src="../mermaid.min.js"></script><script>
mermaid.initialize({{startOnLoad:false,theme:'neutral',er:{{useMaxWidth:false,layoutDirection:'{'LR' if i in (2, 5, 10) else 'TB'}',minEntityWidth:100,fontSize:14,entityPadding:10}}}});
mermaid.run().then(()=>{{document.title='pronto'}}).catch(e=>{{document.title='erro: '+e}});
</script></body></html>"""
    (AQUI / 'figs' / f'd{i:02d}.html').write_text(html, encoding='utf-8')
    meta.append({'n': i, 'titulo': titulo, 'tabelas': tabelas, 'stubs': stubs})
    print(i, titulo, len(todas), 'entidades', len(rel), 'relacoes')
(AQUI / 'figs' / 'meta.json').write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf-8')
