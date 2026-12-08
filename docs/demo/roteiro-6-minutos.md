# Roteiro de 6 minutos: apresentação do site

Versão curta do [roteiro de 15 minutos](roteiro-da-demo.md), para a parte da banca em que o site é mostrado funcionando. A ideia é contar **um dia de trabalho** com quatro pessoas do seed (funcionário, gestor, RH) e fechar com os números do projeto. O que não cabe nos 6 minutos está na última seção, pronto para responder perguntas.

**Existe um vídeo deste roteiro** (gravado no ambiente do Azure em 07/12/2026), com legendas de "o que dizer". Ele serve para o dono ver o ritmo e de plano B se a rede falhar. Para gerar de novo: `SITE=https://<site>.azurewebsites.net node deploy/azure/gravar-roteiro.mjs <pasta>` (veja o cabeçalho do script; ele altera o sistema, então só em ambiente de demonstração).

## O que mostrar (6 minutos)

| Tempo | Quem | O que fazer | O que dizer |
|---|---|---|---|
| 0:00 a 0:25 | tela de entrar | Mostre a tela de login e o endereço `https://...azurewebsites.net` | É um sistema web de RH com três perfis (funcionário, gestor e RH), no ar no Azure, com HTTPS. Vou mostrar o dia a dia de três pessoas. |
| 0:25 a 1:15 | **Diego** (funcionário) | Entre. Mostre o início (ponto, banco de horas, férias, avisos). **Registrar entrada**. Abra **Meu ponto**. | A hora vem do servidor; o sistema cuida de intervalo, jornada e banco de horas. No espelho ele confere as horas e pode pedir ajuste. |
| 1:15 a 2:00 | **Diego** | **Férias → Pedir férias**: 15 dias começando numa segunda-feira daqui a mais de 30 dias, com uma mensagem. **Enviar pedido**. | O sistema confere saldo, antecedência e sobreposição antes de aceitar (a lista de conferências aparece no formulário). O pedido vai ao gestor e depois ao RH, e cada decisão gera um e-mail. |
| 2:00 a 2:30 | **Rafael** (gestor) | **Painel da equipe**: **Aprovar** o pedido do Diego. | Primeira etapa: só o gestor do setor aprova. |
| 2:30 a 3:00 | **Helena** (RH) | Abra **Revisar** em "Pedidos de férias": **Confirmar** o pedido do Diego. | Segunda etapa: o RH confirma e o Diego passa a ver o pedido como aprovado. |
| 3:00 a 4:00 | **Helena** | **Painel** (pendências, presença agora, últimas alterações). **Pedidos de benefícios**: **Aprovar** um. **Log de auditoria**. | Um benefício só fica ativo depois de aprovado. Tudo o que foi feito fica no log (quem, quando e o quê) e nenhuma tela edita nem apaga esse registro. |
| 4:00 a 4:45 | **Lucas** (funcionário) | **Holerites → Baixar PDF**. | Os arquivos ficam no armazenamento do Azure; o download usa um link temporário que vale poucos minutos. |
| 4:45 a 5:30 | **Lucas** | Digite na barra do navegador o endereço `/rh/painel`. | O perfil vem da sessão: o sistema recusa, e a API também responde 403. Cada pessoa só vê o que é dela. |
| 5:30 a 6:00 | slide ou cartão | Os números do projeto. | 226 operações na API, 48 tabelas, 5.733 testes automatizados, 13 casos de teste aprovados no sistema real, no ar no Azure com HTTPS. Fica como melhoria: aplicativo móvel, ponto offline e perfil Admin. |

## Preparação (véspera e uma hora antes)

1. **Ambiente no ar:** recrie na véspera, seguindo [`docs/azure/passo-a-passo.md`](../azure/passo-a-passo.md), com o seed e os exemplos (holerites e atestado). Confira o `/health` e o login das quatro pessoas.
2. **Quatro janelas (ou perfis) do navegador já logadas:** `diego.farias`, `rafael.costa`, `helena.martins` e `lucas.pereira` (senha `Demo#RH2026`, domínio `@rhsystem-demo.example`). **Ao vivo ninguém digita login**: troque de janela. No vídeo, a mesma janela troca de pessoa (sair e entrar) para caber numa só gravação.
3. **Tela de 1280 px ou mais** (o site foi desenhado só para computador) e zoom 100%.
4. **Dados do dia:** o Diego não pode ter batido o ponto hoje; o pedido de férias dele precisa de datas de hoje (o sistema recusa antecedência menor que 30 dias, início em véspera de feriado ou fim de semana e sobreposição com férias dele). O painel da Helena deve ter pelo menos dois pedidos de benefício e um pedido de férias esperando.
5. **Ensaiar uma vez** no mesmo ambiente: o roteiro consome os pedidos do seed (um pedido de benefício e o pedido novo do Diego). Para ensaiar de novo, recrie o seed ou use outras pessoas.
6. **Plano B:** o vídeo gravado deste roteiro e prints de cada passo.
7. **Dica de tempo:** o passo das férias é o mais longo (três pessoas). Se estiver atrasado, pule o espelho de ponto do Diego e o log de auditoria.

## Se sobrar tempo ou a banca perguntar

Todos estes fluxos funcionam e têm teste (os 13 casos do TCC e o [roteiro de 15 minutos](roteiro-da-demo.md)):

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
