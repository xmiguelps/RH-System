"""Le os scripts V*.sql do repositorio e produz o esquema completo (colunas, tipos, nulidade, PK, FK, unicidade).
Reaproveita as funcoes de leitura do gerar_der.py do grupo (somente leitura do repositorio)."""
import importlib.util
import json
import re
import sys
from pathlib import Path

REPO = Path(r'C:\Users\User\dev\RH-System')
spec = importlib.util.spec_from_file_location('gerar_der', REPO / 'Banco de Dados' / 'Modelagem' / 'gerar_der.py')
g = importlib.util.module_from_spec(spec)
spec.loader.exec_module(g)

MODULOS = [
    ('Estrutura organizacional e acesso', ['CARGOS', 'SETORES', 'GESTORES', 'NIVEIS_DE_ACESSO', 'FUNCIONARIOS', 'FUNCIONARIOS_DETALHES',
        'FUNCIONARIOS_DOCUMENTOS', 'DEPENDENTES', 'DESLIGAMENTOS_AGENDADOS', 'USUARIOS', 'USUARIOS_TOKENS_SENHA', 'REFRESH_TOKENS']),
    ('Jornada, férias e ausências', ['PONTOS', 'PONTOS_MARCACOES', 'PONTOS_MANUTENCOES', 'PONTOS_MANUTENCOES_ITENS', 'BANCOS_HORAS',
        'FERIADOS', 'FERIAS', 'ATESTADOS']),
    ('Treinamentos e certificados', ['TREINAMENTOS', 'TREINAMENTOS_MODULOS', 'TREINAMENTOS_MODULOS_PROGRESSO', 'TREINAMENTOS_FUNCIONARIOS',
        'TREINAMENTOS_CERTIFICADOS', 'TREINAMENTOS_PUBLICO']),
    ('Formulários', ['FORMULARIOS', 'FORMULARIOS_PERGUNTAS', 'FORMULARIOS_PERGUNTAS_ALTERNATIVAS', 'FORMULARIOS_RESPOSTAS',
        'FORMULARIOS_PARTICIPACOES', 'FORMULARIOS_DESTINATARIOS', 'FORMULARIOS_CANDIDATOS']),
    ('Benefícios, pagamento, comunicação e advertências', ['BENEFICIOS', 'BENEFICIOS_FUNCIONARIOS', 'TRAJETOS_VALE_TRANSPORTE',
        'PAGAMENTOS_EXCECOES', 'HOLERITES', 'AVISOS', 'AVISOS_VISUALIZACOES', 'ADVERTENCIAS']),
    ('Apoio e auditoria', ['AUDITORIA_EVENTOS', 'AUDITORIA_MUDANCAS', 'SEQUENCIAS', 'TAREFAS_AGENDADAS', 'FILA_EMAILS', 'IMPORTACOES',
        'CONFIGURACOES_EMPRESA']),
]


def tipo_completo(resto: str) -> str:
    m = re.match(r'(\w+)\s*(\(([^)]*)\))?(\s+UNSIGNED)?', resto, flags=re.I)
    if not m:
        return 'TEXT'
    nome = m.group(1).upper()
    if nome == 'ENUM':
        return 'ENUM'
    if nome == 'BOOLEAN':
        return 'BOOLEAN'
    arg = (m.group(3) or '').replace(' ', '')
    return f'{nome}({arg})' if arg else nome


def ler():
    sql = '\n'.join(g.sem_comentarios(p.read_text(encoding='utf-8')) for p in sorted(g.SCRIPTS.glob('V*.sql')))
    base = g.ler_esquema(sql)
    esquema = {}
    for m in re.finditer(r'CREATE TABLE\s+(?:IF NOT EXISTS\s+)?`?(\w+)`?', sql, flags=re.I):
        nome = m.group(1).upper()
        colunas, unicas = [], set()
        for item in g.partir_na_virgula(g.corpo_da_tabela(sql, m.end())):
            primeira = item.split(None, 1)[0].upper() if item else ''
            if primeira in g.PALAVRAS_DE_REGRA:
                u = re.search(r'UNIQUE(?:\s+KEY)?\s+(?:\w+\s*)?\(([^)]*)\)', item, flags=re.I)
                if u and primeira in ('UNIQUE', 'CONSTRAINT'):
                    unicas.update(c.strip().strip('`').upper() for c in u.group(1).split(','))
                continue
            partes = item.split(None, 1)
            col = partes[0].strip('`').upper()
            resto = partes[1] if len(partes) > 1 else ''
            nulo = not re.search(r'NOT\s+NULL|PRIMARY\s+KEY', resto, flags=re.I)
            if re.search(r'\bUNIQUE\b', resto, flags=re.I):
                unicas.add(col)
            colunas.append({'nome': col, 'tipo': tipo_completo(resto), 'nulo': nulo,
                            'auto': bool(re.search(r'AUTO_INCREMENT', resto, flags=re.I))})
        b = base[nome]
        for am in re.finditer(r'ALTER TABLE\s+`?%s`?\s+ADD\s+COLUMN\s+`?(\w+)`?\s+([^;]*);' % nome, sql, flags=re.I):
            resto = am.group(2)
            colunas.append({'nome': am.group(1).upper(), 'tipo': tipo_completo(resto),
                            'nulo': not re.search(r'NOT\s+NULL', resto, flags=re.I), 'auto': False})
        esquema[nome] = {'colunas': colunas, 'pks': sorted(b['pks']), 'fks': sorted(set(b['fks'])), 'unicas': sorted(unicas)}
    return esquema


if __name__ == '__main__':
    e = ler()
    nomes_mod = [t for _, ts in MODULOS for t in ts]
    faltam = sorted(set(e) - set(nomes_mod)); sobram = sorted(set(nomes_mod) - set(e))
    print('tabelas:', len(e), '| FKs:', sum(len(t['fks']) for t in e.values()), '| colunas:', sum(len(t['colunas']) for t in e.values()))
    print('fora dos modulos:', faltam, '| nos modulos mas inexistentes:', sobram, '| repetidas:', len(nomes_mod) - len(set(nomes_mod)))
    out = Path(sys.argv[1]) if len(sys.argv) > 1 else None
    if out:
        out.write_text(json.dumps({'esquema': e, 'modulos': MODULOS}, ensure_ascii=False, indent=1), encoding='utf-8')
        print('gravado', out)
