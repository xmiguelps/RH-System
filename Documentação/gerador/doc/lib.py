import sys
import re
import docx
from docx.shared import Cm, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

FONTE = 'Aptos'
MONO = 'Consolas'
LARGURA_UTIL_CM = 15.9

CORES_SITUACAO = {
    'Atendido': 'E2F0D9',
    'Atendido com mudança': 'E2F0D9',
    'Parcial': 'FFF2CC',
    'Não implementado': 'F8D7DA',
    'Não avaliado': 'E7E6E6',
    'Aprovado': 'E2F0D9',
    'Reprovado': 'F8D7DA',
    'Bloqueado': 'E7E6E6',
}


class Montador:
    def __init__(self, doc):
        self.doc = doc
        self.n_fig = 0
        self.n_tab = 0

    # ---------- baixo nível ----------
    def _fonte(self, run, tamanho=12, negrito=False, italico=False, cor=None, mono=False):
        nome = MONO if mono else FONTE
        rpr = run._r.get_or_add_rPr()
        for t in ('w:rFonts', 'w:b', 'w:bCs', 'w:i', 'w:iCs', 'w:sz', 'w:szCs', 'w:lang', 'w:color'):
            for e in rpr.findall(qn(t)):
                rpr.remove(e)
        rf = OxmlElement('w:rFonts')
        for a in ('ascii', 'hAnsi', 'eastAsia', 'cs'):
            rf.set(qn('w:' + a), nome)
        rpr.append(rf)
        if negrito:
            rpr.append(OxmlElement('w:b'))
            rpr.append(OxmlElement('w:bCs'))
        if italico:
            rpr.append(OxmlElement('w:i'))
            rpr.append(OxmlElement('w:iCs'))
        if cor:
            c = OxmlElement('w:color')
            c.set(qn('w:val'), cor)
            rpr.append(c)
        for t in ('w:sz', 'w:szCs'):
            e = OxmlElement(t)
            e.set(qn('w:val'), str(int(tamanho * 2)))
            rpr.append(e)
        lang = OxmlElement('w:lang')
        lang.set(qn('w:val'), 'pt-BR')
        rpr.append(lang)

    def runs(self, par, texto, tamanho=12, negrito=False, italico=False, cor=None):
        """**negrito** e `codigo` dentro do texto."""
        partes = re.split(r'(\*\*.+?\*\*|`.+?`)', texto)
        for parte in partes:
            if not parte:
                continue
            if parte.startswith('**') and parte.endswith('**'):
                r = par.add_run(parte[2:-2])
                self._fonte(r, tamanho, True, italico, cor)
            elif parte.startswith('`') and parte.endswith('`'):
                r = par.add_run(parte[1:-1])
                self._fonte(r, tamanho * 0.9, negrito, italico, cor, mono=True)
            else:
                r = par.add_run(parte)
                self._fonte(r, tamanho, negrito, italico, cor)

    def _espaco(self, par, antes=0, depois=10, linha=1.15, manter_com_proximo=False, nao_quebrar=False):
        pf = par.paragraph_format
        pf.space_before = Pt(antes)
        pf.space_after = Pt(depois)
        if linha:
            pf.line_spacing = linha
        if manter_com_proximo:
            pf.keep_with_next = True
        if nao_quebrar:
            pf.keep_together = True

    # ---------- blocos ----------
    def p(self, texto, alinhamento='both', antes=0, depois=10, tamanho=12, negrito=False, italico=False, cor=None, manter=False):
        par = self.doc.add_paragraph()
        par.alignment = {'both': WD_ALIGN_PARAGRAPH.JUSTIFY, 'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER, 'right': WD_ALIGN_PARAGRAPH.RIGHT}[alinhamento]
        self._espaco(par, antes, depois, manter_com_proximo=manter)
        self.runs(par, texto, tamanho, negrito, italico, cor)
        return par

    def h1(self, texto, quebra=True):
        corpo = self.doc.element.body
        ant = list(corpo)[-2] if len(list(corpo)) >= 2 else None
        if ant is not None and ant.tag == qn('w:p') and not ''.join(t.text or '' for t in ant.iter(qn('w:t'))) and not ant.findall('.//' + qn('w:drawing')) and not ant.findall('.//' + qn('w:br')):
            corpo.remove(ant)
        par = self.doc.add_paragraph(style='Heading 1')
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        par.paragraph_format.page_break_before = quebra
        self._espaco(par, 0, 18, linha=None, manter_com_proximo=True)
        r = par.add_run(texto)
        self._fonte(r, 20, True, False, '000000')
        return par

    def h2(self, texto):
        par = self.doc.add_paragraph(style='Heading 2')
        self._espaco(par, 16, 8, linha=None, manter_com_proximo=True)
        r = par.add_run(texto)
        self._fonte(r, 18, True, False, '000000')
        return par

    def h3(self, texto):
        par = self.doc.add_paragraph(style='Heading 3')
        self._espaco(par, 12, 6, linha=None, manter_com_proximo=True)
        r = par.add_run(texto)
        self._fonte(r, 14, True, False, '000000')
        return par

    def rotulo(self, texto):
        """Título em negrito dentro do texto, sem entrar no sumário."""
        return self.p(texto, 'left', antes=8, depois=4, negrito=True, manter=True)

    def lista(self, itens, tamanho=12, depois=4, alinhamento='both'):
        for i, texto in enumerate(itens):
            par = self.doc.add_paragraph(style='List Paragraph')
            ppr = par._p.get_or_add_pPr()
            num = OxmlElement('w:numPr')
            il = OxmlElement('w:ilvl')
            il.set(qn('w:val'), '0')
            ni = OxmlElement('w:numId')
            ni.set(qn('w:val'), '10')
            num.append(il)
            num.append(ni)
            ppr.append(num)
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if alinhamento == 'both' else WD_ALIGN_PARAGRAPH.LEFT
            self._espaco(par, 0, depois if i < len(itens) - 1 else 10)
            self.runs(par, texto, tamanho)

    def numerada(self, itens, tamanho=12):
        for i, texto in enumerate(itens, 1):
            par = self.doc.add_paragraph(style='List Paragraph')
            pf = par.paragraph_format
            pf.left_indent = Cm(1.25)
            pf.first_line_indent = Cm(-0.75)
            par.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
            self._espaco(par, 0, 4 if i < len(itens) else 10)
            self.runs(par, f'{i}.  ' + texto, tamanho)

    def quebra_de_pagina(self):
        par = self.doc.add_paragraph()
        par.add_run().add_break(WD_BREAK.PAGE)
        self._espaco(par, 0, 0, linha=None)

    def legenda(self, tipo, texto, fonte=None):
        if tipo == 'Figura':
            self.n_fig += 1
            n = self.n_fig
        else:
            self.n_tab += 1
            n = self.n_tab
        par = self.p(f'**{tipo} {n}** – {texto}', 'center' if tipo == 'Figura' else 'left', antes=2 if tipo == 'Figura' else 6, depois=2 if fonte else 12, tamanho=10)
        if tipo == 'Tabela':
            par.paragraph_format.keep_with_next = True
        if fonte:
            self.p(fonte, 'center', antes=0, depois=12, tamanho=9, italico=True)
        return n

    def figura(self, caminho, largura_cm, titulo, fonte='Fonte: elaborado pelos autores.', altura_max_cm=None):
        par = self.doc.add_paragraph()
        par.alignment = WD_ALIGN_PARAGRAPH.CENTER
        self._espaco(par, 6, 2, linha=None, manter_com_proximo=True)
        run = par.add_run()
        if altura_max_cm:
            from PIL import Image
            w, h = Image.open(caminho).size
            if largura_cm * h / w > altura_max_cm:
                largura_cm = altura_max_cm * w / h
        run.add_picture(caminho, width=Cm(largura_cm))
        self.legenda('Figura', titulo, fonte)

    # ---------- tabelas ----------
    def _celula(self, cel, texto, larg_cm, tamanho, negrito=False, cor_texto=None, fundo=None, alinhamento='left', primeira=False):
        tcpr = cel._tc.get_or_add_tcPr()
        for e in tcpr.findall(qn('w:tcW')):
            tcpr.remove(e)
        w = OxmlElement('w:tcW')
        w.set(qn('w:w'), str(int(larg_cm * 567)))
        w.set(qn('w:type'), 'dxa')
        tcpr.insert(0, w)
        if fundo:
            for e in tcpr.findall(qn('w:shd')):
                tcpr.remove(e)
            shd = OxmlElement('w:shd')
            shd.set(qn('w:val'), 'clear')
            shd.set(qn('w:color'), 'auto')
            shd.set(qn('w:fill'), fundo)
            tcpr.append(shd)
        linhas = texto.split('\n') if isinstance(texto, str) else [str(texto)]
        primeiro = True
        for linha in linhas:
            par = cel.paragraphs[0] if primeiro else cel.add_paragraph()
            primeiro = False
            par.alignment = {'left': WD_ALIGN_PARAGRAPH.LEFT, 'center': WD_ALIGN_PARAGRAPH.CENTER}[alinhamento]
            self._espaco(par, 2, 2, linha=1.0)
            self.runs(par, linha, tamanho, negrito, False, cor_texto)

    def tabela(self, cabecalho, linhas, larguras, tamanho=10, coluna_id=False, coluna_situacao=None, centralizar=(), repetir_cabecalho=True, titulo=None, manter_junta=False):
        """larguras em cm (soma ~15.9). coluna_situacao: indice da coluna cujo 1o trecho (antes da quebra de linha) vira a cor."""
        if titulo:
            self.legenda('Tabela', titulo)
        total = sum(larguras)
        tab = self.doc.add_table(rows=1, cols=len(cabecalho))
        tab.style = self.doc.styles['Table Grid']
        tab.autofit = False
        tbl = tab._tbl
        tblpr = tbl.tblPr
        for e in tblpr.findall(qn('w:tblW')):
            tblpr.remove(e)
        tw = OxmlElement('w:tblW')
        tw.set(qn('w:w'), str(int(total * 567)))
        tw.set(qn('w:type'), 'dxa')
        tblpr.append(tw)
        lay = OxmlElement('w:tblLayout')
        lay.set(qn('w:type'), 'fixed')
        tblpr.append(lay)
        grade = tbl.find(qn('w:tblGrid'))
        for g, l in zip(grade.findall(qn('w:gridCol')), larguras):
            g.set(qn('w:w'), str(int(l * 567)))
        # cabecalho
        for i, (c, l) in enumerate(zip(cabecalho, larguras)):
            self._celula(tab.rows[0].cells[i], c, l, tamanho, True, 'FFFFFF', '153D63', 'center')
        trpr = tab.rows[0]._tr.get_or_add_trPr()
        if repetir_cabecalho:
            trpr.append(OxmlElement('w:tblHeader'))
        trpr.append(OxmlElement('w:cantSplit'))
        for linha in linhas:
            row = tab.add_row()
            rpr = row._tr.get_or_add_trPr()
            rpr.append(OxmlElement('w:cantSplit'))
            for i, (v, l) in enumerate(zip(linha, larguras)):
                fundo = None
                cor = None
                neg = False
                if coluna_situacao is not None and i == coluna_situacao:
                    rotulo = str(v).split('\n')[0].strip('*')
                    fundo = CORES_SITUACAO.get(rotulo)
                    v = ('**' + str(v).split('\n')[0].strip('*') + '**') + ('\n' + '\n'.join(str(v).split('\n')[1:]) if '\n' in str(v) else '')
                if coluna_id and i == 0:
                    cor = '275317'
                self._celula(row.cells[i], v, l, tamanho, neg, cor, fundo, 'center' if i in centralizar else 'left')
        # cabecalho + 2 primeiras linhas sempre juntos; com manter_junta a tabela inteira (se couber numa pagina)
        n = len(tab.rows)
        for r, row in enumerate(tab.rows):
            if manter_junta and r < n - 1 or r < 2:
                for cel in row.cells:
                    for par in cel.paragraphs:
                        par.paragraph_format.keep_with_next = True
        self.p('', depois=6, tamanho=4)
        return tab


def aparar_fundo(im, margem=24, minimo=300):
    """Corta as linhas uniformes (cor de fundo) do pe da imagem."""
    import numpy as np
    a = np.asarray(im.convert('RGB')).astype(int)
    h = a.shape[0]
    bg = a[h - 1, 2]
    uniforme = (np.abs(a - bg).max(axis=(1, 2)) <= 4)
    ult = h - 1
    while ult > minimo and uniforme[ult]:
        ult -= 1
    return im.crop((0, 0, im.width, min(h, ult + 1 + margem)))
