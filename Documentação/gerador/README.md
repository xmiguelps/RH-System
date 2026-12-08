# Gerador do documento do TCC

Os scripts que montam `Documentação/TCC - SENAI DEV.docx` a partir do que existe no repositório e do que foi executado de verdade (casos de teste, capturas de tela, esquema do banco). Ficam aqui para que o documento possa ser corrigido ou atualizado sem refazer tudo à mão.

**Windows e Microsoft Word são necessários** só no último passo (atualizar sumário e campos e salvar o PDF). O resto roda em qualquer sistema.

## Reconstruir o documento

1. Python 3 com `python-docx`, `pillow`, `numpy` e `pymupdf` (`pip install python-docx pillow numpy pymupdf`).
2. `bash Documentação/gerador/doc/build.sh`
   - `montar.py` abre `doc/original.docx` (a capa, o sumário, o cabeçalho e o rodapé originais), apaga o resto e escreve os capítulos 1 a 10, as referências e o apêndice com os textos de `c1.py` a `c4.py`, as imagens de `tcc/` e os dados de `tcc/*.json`; grava `doc/TCC-corrigido-bruto.docx`;
   - `atualizar.ps1` abre esse arquivo no Word, atualiza o sumário e os campos e grava `doc/TCC-corrigido.docx` e `doc/TCC-corrigido.pdf`.
3. Confira: `python doc/ver.py doc/TCC-corrigido.pdf 1,2,3 0.6 doc/qa/folha.png 3` gera uma folha de páginas para olhar; `python doc/pouco.py` lista páginas em branco ou quase vazias (rode dentro de `doc/`).
4. Copie `doc/TCC-corrigido.docx` para `Documentação/TCC - SENAI DEV.docx` numa branch, como qualquer outra mudança.

Para mudar um texto, edite `c1.py` a `c4.py` (um por grupo de capítulos); as funções de estilo ficam em `lib.py`. Números do projeto (testes, tabelas, pull requests) são escritos à mão nesses arquivos: atualize-os quando mudarem.

## O que existe em `tcc/`

| Pasta ou arquivo | Para quê |
|---|---|
| `telas/`, `evidencias/`, `figs/` | as imagens do documento: telas do sistema (capítulo 7), evidências dos casos de teste (8.4.1) e diagramas (capítulos 4 e 5). Dados **fictícios**; nenhum e-mail real. |
| `resultados.json`, `unicas.json`, `esquema.json` | o resultado de cada caso de teste (CT01 a CT13), as restrições UNIQUE do banco e o esquema lido do MySQL |
| `ct_1.mjs` a `ct_4.mjs`, `ct_base.mjs` | executam os 13 casos de teste no sistema em funcionamento (Playwright e consultas ao MySQL) e gravam `resultados.json` e as evidências |
| `telas.mjs`, `ficha.mjs`, `menu.mjs`, `publicas.mjs`, `lote.mjs`, `unicas.mjs`, `latencia.mjs`, `retomar_*.mjs` | capturas de tela, medições e refações pontuais de uma imagem |
| `esquema.py`, `gerar_mmd.py`, `renderizar.mjs` | leem o esquema do banco e desenham os diagramas por módulo |
| `comum.mjs` | ajudantes: abre o navegador (Edge, em português), entra com uma pessoa do seed e **troca o e-mail real do dono por um fictício antes de cada captura** |

## Refazer as capturas e os casos de teste

Precisa do sistema rodando (veja `README.md` da raiz e `Banco de Dados/Demo/LEIA-ME.md`): MySQL, API e site em `localhost`, com o seed da demonstração, e o Microsoft Edge. Antes de capturar, defina `EMAIL_REAL_DO_DONO` com o e-mail real do login do dono no seed (sem isso `higienizar` recusa, para não deixar o e-mail verdadeiro aparecer numa imagem). Exemplo: `node Documentação/gerador/tcc/ct_1.mjs`.

**Atenção:** os casos de teste alteram o sistema (cadastram pessoas, enviam pedidos). Rode só em ambiente de demonstração.

## Regras que valem para este documento

- Nada é marcado como aprovado antes de ser executado; resultado reprovado fica no texto.
- O que não foi feito é dito (aplicativo móvel, ponto offline, perfil Admin, semáforo, régua, clima, horas extras).
- O e-mail real do dono, senhas e chaves nunca entram no texto, nas imagens nem aqui.
