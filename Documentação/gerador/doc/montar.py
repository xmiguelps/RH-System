# Monta o TCC corrigido a partir do docx original (capa, sumario, cabecalho e rodape preservados)
import sys, os, json
SCR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))   # pasta Documentação\gerador
sys.path.insert(0, SCR + r'\doc')
from lib import *
import c1, c2, c3, c4

REPO = os.path.dirname(os.path.dirname(SCR))   # raiz do repositório
TCC = SCR + r'\tcc'

esq = json.load(open(TCC + r'\esquema.json', encoding='utf-8'))
meta = json.load(open(TCC + r'\figs\meta.json', encoding='utf-8'))
ctx = {
    'telas': TCC + r'\telas',
    'evid': TCC + r'\evidencias',
    'tmp': SCR + r'\doc\tmp',
    'figs': {i: TCC + r'\figs\d%02d.png' % i for i in range(1, 11)},
    'mer': REPO + r'\Banco de Dados\Modelagem\MER_RHSystem.drawio.png',
    'der': REPO + r'\Banco de Dados\DER.png',
    'figma_meu_ponto': REPO + r'\Figma\telas\33-func-meu-ponto.png',
    'esquema': esq['esquema'],
    'modulos': esq['modulos'],
    'meta': meta,
    'resultados': json.load(open(TCC + r'\resultados.json', encoding='utf-8')),
    'unicas': json.load(open(TCC + r'\unicas.json', encoding='utf-8')),
}
os.makedirs(ctx['tmp'], exist_ok=True)
for k in ('mer', 'der', 'figma_meu_ponto'):
    assert os.path.exists(ctx[k]), ctx[k]

doc = docx.Document(SCR + r'\doc\original.docx')

# O sumario cresceu uma linha (secao 8.5 nova) e o paragrafo final do campo caia sozinho numa pagina em branco:
# 1 pt a menos de espaco entre as linhas do sumario (de 100 para 80 vinte avos de ponto) da a folga necessaria.
_W = '{http://schemas.openxmlformats.org/wordprocessingml/2006/main}'
for _estilo in doc.styles.element.findall(_W + 'style'):
    if _estilo.get(_W + 'styleId') in ('TOC1', 'TOC2', 'TOC3'):
        _estilo.find(_W + 'pPr').find(_W + 'spacing').set(_W + 'after', '80')
body = doc.element.body
elementos = list(body)
# 0-20: capa, SUMARIO e o sumario automatico; o ultimo e a secao (margens, cabecalho e rodape)
for e in elementos[21:-1]:
    body.remove(e)

# Capa: acrescenta os dois orientadores logo abaixo dos autores (a capa original so tinha os autores).
# Tres dos cinco paragrafos vazios entre os autores e a cidade saem para a capa continuar numa pagina so.
import copy
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
ORIENTADORES = ['Philippe Correia dos Santos Brito', 'Ana Beatriz Rodrigues Vilar de Araujo']


def _run_capa(texto=None):
    r = OxmlElement('w:r')
    if texto is None:
        r.append(OxmlElement('w:br'))
        return r
    pr = OxmlElement('w:rPr')
    for tag in ('w:sz', 'w:szCs'):
        el = OxmlElement(tag)
        el.set(qn('w:val'), '32')
        pr.append(el)
    r.append(pr)
    t = OxmlElement('w:t')
    t.text = texto
    r.append(t)
    return r


autores = elementos[12]
for vazio in elementos[13:16]:
    body.remove(vazio)
espaco = copy.deepcopy(autores)
orientadores = copy.deepcopy(autores)
for par in (espaco, orientadores):
    for r in par.findall(qn('w:r')):
        par.remove(r)
for i, linha in enumerate(['Orientadores:'] + ORIENTADORES):
    if i:
        orientadores.append(_run_capa())
    orientadores.append(_run_capa(linha))
autores.addnext(espaco)
espaco.addnext(orientadores)

m = Montador(doc)
for modulo in (c1, c2, c3, c4):
    modulo.construir(m, ctx)

doc.core_properties.title = 'Aplicação Automatizada de Recursos Humanos'
saida = SCR + r'\doc\TCC-corrigido-bruto.docx'
doc.save(saida)
print('salvo', saida, 'figuras', m.n_fig, 'tabelas', m.n_tab)
