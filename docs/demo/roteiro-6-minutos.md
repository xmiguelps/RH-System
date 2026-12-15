# Roteiro de 6 minutos: passeio pelas áreas principais do site

Versão curta do [roteiro de 15 minutos](roteiro-da-demo.md), para a parte da banca em que o site é mostrado funcionando. A ideia é um **passeio pelo site**: os três perfis (funcionário, gestor e RH), o que cada um enxerga no menu e o essencial de cada área, com apenas duas ações ao vivo (aprovar e confirmar um pedido de férias). O que não cabe nos 6 minutos está na última seção, pronto para responder perguntas.

**Existe um vídeo deste passeio** (gravado no ambiente do Azure em 14/12/2026, sem áudio), com legendas de "o que dizer" e os mesmos tempos da tabela abaixo. Ele serve de plano B se a rede falhar e de ensaio. Para gravar de novo: `SITE=https://<site>.azurewebsites.net node deploy/azure/gravar-passeio.mjs <pasta>` (veja o cabeçalho do script). Ele altera o sistema (o Lucas registra a entrada, o Rafael aprova e a Helena confirma o pedido de férias do Lucas), então só em ambiente de demonstração; com `--sem-alterar` ele percorre as mesmas telas e só mostra os botões, sem clicar neles, e com `--sem-legendas` grava só as ações (cursor e cliques), sem as falas e sem o cartão final, com os mesmos tempos, para narrar por cima. O roteiro anterior, o de "um dia de trabalho" (ponto, pedido de férias em duas etapas e holerite), continua com o script `deploy/azure/gravar-roteiro.mjs`.

## O que mostrar (6 minutos)

Três pessoas do seed, uma por perfil: **Lucas** (funcionário), **Rafael** (gestor de Tecnologia) e **Helena** (RH). Cada uma fica numa janela do navegador já logada.

| Tempo | Quem | O que fazer | O que dizer |
|---|---|---|---|
| 0:00 a 0:30 | tela de entrar | Mostre a tela de login e o endereço `https://...azurewebsites.net`. | É um sistema web de RH, no ar no Azure com HTTPS. Tem três perfis (funcionário, gestor e RH) e o menu muda conforme o perfil. Vou passar pelas áreas principais de cada um. |
| 0:30 a 1:00 | **Lucas** (funcionário) | **Início**: ponto de hoje, banco de horas, férias e avisos. Clique em **Registrar entrada**. | A tela inicial junta o que a pessoa precisa no dia. A hora do ponto vem do servidor, não do computador dela. |
| 1:00 a 1:30 | **Lucas** | **Meu ponto** (espelho do mês) e **Férias** (saldo, pedidos e o botão **Pedir férias**; abra o formulário e mostre as conferências, sem enviar). | O espelho mostra o mês com as horas e permite pedir ajuste ou enviar atestado. Nas férias, o sistema confere saldo, antecedência e sobreposição antes de aceitar. |
| 1:30 a 2:00 | **Lucas** | **Holerites → Baixar PDF**. Depois passe pelo menu: **Avisos**, **Treinamentos**, **Benefícios**. | Os arquivos ficam no armazenamento do Azure e o download usa um link temporário. O resto do menu é a comunicação do RH, os treinamentos com certificado e os benefícios da pessoa. |
| 2:00 a 2:45 | **Rafael** (gestor) | **Painel da equipe**: quem está trabalhando hoje, a linha do tempo de férias da equipe e **Esperando sua aprovação**. Clique em **Aprovar** no pedido do Lucas. | O gestor só enxerga o próprio setor. O pedido do Lucas chegou aqui e é a primeira etapa; depois ele vai ao RH. |
| 2:45 a 3:15 | **Rafael** | **Ponto da equipe** (pedidos de ajuste e atestados) e, se der, **Formulários** ou **Advertências** do setor. | Ele acompanha o ponto da equipe, aprova ajustes e participa de avaliações e advertências do setor. |
| 3:15 a 4:00 | **Helena** (RH) | **Painel**: pendências, presença agora e treinamentos em andamento. Em **Pedidos de férias**, abra **Revisar** e **Confirme** o pedido do Lucas. | O RH enxerga a empresa toda. O pedido que o Rafael aprovou chegou aqui; com a confirmação do RH ele passa a valer para o Lucas. |
| 4:00 a 4:45 | **Helena** | **Colaboradores** (lista, filtros e ficha; mostre os botões **Adicionar colaborador** e **Enviar holerites em lote**). | Aqui o RH cadastra e acompanha as pessoas. Dá para adicionar uma pessoa ou importar uma planilha (opção dentro de **Adicionar colaborador**), e enviar os holerites de todos de uma vez. |
| 4:45 a 5:15 | **Helena** | **Treinamentos** e **Formulários** (passe rápido), **Ponto e feriados** e **Cadastros** (cargos e setores). | Treinamentos obrigatórios com certificado, formulários de admissão, avaliação e pesquisa, espelho de ponto de todos e as tabelas de apoio que viram as opções do sistema. |
| 5:15 a 5:35 | **Helena** | **Log de auditoria**: mostre as linhas mais recentes (a aprovação do Rafael e a confirmação dela). | Tudo o que foi feito fica registrado (quem, quando e o quê) e nenhuma tela edita nem apaga esse registro. |
| 5:35 a 6:00 | **Lucas** | Digite na barra do navegador o endereço `/rh/painel`. Depois mostre o slide dos números. | O perfil vem da sessão: o sistema recusa, e a API também responde 403. Cada pessoa só vê o que é dela. 226 operações na API, 48 tabelas, 5.733 testes automatizados e 13 casos de teste aprovados no sistema real. |

## Preparação (véspera e uma hora antes)

1. **Ambiente no ar:** recrie na véspera, seguindo [`docs/azure/passo-a-passo.md`](../azure/passo-a-passo.md), com o seed e os exemplos (holerites e atestado). Confira o `/health` e o login das três pessoas.
2. **Três janelas (ou perfis) do navegador já logadas:** `lucas.pereira`, `rafael.costa` e `helena.martins` (senha `Demo#RH2026`, domínio `@rhsystem-demo.example`). **Ao vivo ninguém digita login**: troque de janela. Abra cada tela do passeio uma vez antes de começar, para o sistema "aquecer".
3. **Tela de 1280 px ou mais** (o site foi desenhado só para computador) e zoom 100%.
4. **Dados do dia:**
   - O pedido de férias do Lucas (22/01 a 05/02) tem de estar **esperando o Rafael** (vem do seed) e o da Camila **esperando o RH**. O painel da Helena também mostra pedidos de benefícios.
   - O Lucas não pode ter batido o ponto no dia.
   - **Presença agora:** o seed grava o ponto "de hoje" só no dia em que roda. Para o painel da Helena mostrar gente trabalhando, registre a entrada de algumas pessoas (por exemplo Rafael e Lucas) de manhã.
5. **Ensaiar sem clicar em Aprovar e Confirmar:** o seed só roda uma vez, então cada clique gasta uma pendência. Passe por todas as telas, mas deixe os dois cliques para a apresentação.
6. **Plano B:** o vídeo deste passeio e prints de cada tela.
7. **Dica de tempo:** se estiver atrasado, corte **Cadastros**, **Formulários** do setor e o menu extra do Lucas (Avisos, Treinamentos e Benefícios). Não corte o log de auditoria nem a recusa do `/rh/painel`, que são os que mais mostram o cuidado com segurança.

## Se sobrar tempo ou a banca perguntar

Todos estes fluxos funcionam e têm teste (os 13 casos do TCC e o [roteiro de 15 minutos](roteiro-da-demo.md)):

- **Pedir férias de ponta a ponta** (funcionário pede, gestor aprova, RH confirma e cada decisão gera um e-mail).
- **Importar colaboradores por planilha** (prévia com erros por linha, matrícula gerada, convite na fila).
- **Treinamento com certificado**, inclusive **vídeo por arquivo** (provado no Azure em 07/12/2026: o arquivo vem do armazenamento e toca na tela) e a conferência pública do certificado.
- **Atestado** (a pessoa envia, o RH valida) e **formulário de admissão**.
- **E-mail**: convites, resultados de pedidos e redefinição de senha saem por SMTP; as pessoas fictícias voltam como falha de entrega, de propósito.

## Perguntas prováveis e respostas curtas

- **Por que React e não Flutter?** O site roda em qualquer navegador de computador sem instalar nada; o aplicativo móvel ficou como melhoria (TCC, capítulos 6 e 9).
- **E o ponto offline?** Não foi feito: o registro exige a API no ar (TCC, `docs/demo/limitacoes.md`). Também não é um registrador de ponto homologado (Portaria MTP 671/2021).
- **Está seguro?** Senhas com hash PBKDF2, token de acesso de 15 minutos, perfis por rota, limite de tentativas de login, política de segurança de conteúdo sem violações, HTTPS e auditoria.
- **Onde está hospedado e quanto custa?** Azure (App Service, MySQL gerenciado e Blob), cerca de US$ 2,7 por dia, com crédito de estudante; o ambiente é de demonstração, de instância única.
- **Os testes?** 5.733 automatizados (back-end 4.463, front-end 1.270) e 13 casos executados de ponta a ponta no sistema real, um deles reprovado na primeira execução e corrigido.
