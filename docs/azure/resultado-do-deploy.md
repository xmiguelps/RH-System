# Resultado do deploy no Azure (07/12/2026)

Registro do que foi criado, do que foi provado, do que custou e do que deu errado no primeiro deploy de demonstração. Os comandos estão em [`passo-a-passo.md`](passo-a-passo.md). Nenhum segredo está neste arquivo.

## Resumo

O sistema inteiro (API, site, banco, arquivos e envio de e-mail) foi publicado no Azure e verificado no ambiente publicado, na tarde de 07/12/2026, numa assinatura **Azure for Students**. Tudo funcionou. As diferenças em relação ao plano original (Task 14) vêm de limites da assinatura de estudante, descritos abaixo.

## O que foi criado

Grupo de recursos `rg-rhsystem-demo`, região **Espanha Central** (`spaincentral`), sufixo dos nomes `3uea6`.

| Recurso | Nome | Nível | Observação |
|---|---|---|---|
| App Service Plan (Linux) | `plan-rhsystem-3uea6` | **P0v3** | o plano Basic (B1 e B2) estava sem capacidade na região |
| Web App da API | `rhsystem-api-3uea6` | `DOTNETCORE:10.0` | HTTPS obrigatório, Always On, TLS 1.2 mínimo, FTP desligado |
| Web App do site | `rhsystem-site-3uea6` | `NODE:24-lts` | serve `deploy/azure/site/servidor.mjs` com os cabeçalhos de segurança |
| MySQL Flexible Server | `rhsystem-mysql-3uea6` | Burstable **B1ms**, 8.4.11, 20 GB | 1 vCore, 2 GiB; sem alta disponibilidade; backup de 1 dia; `time_zone = -03:00`, `collation_server = utf8mb4_unicode_ci` |
| Storage Account | `rhsys3uea6arq` | Standard LRS, Hot | sem acesso público; contêiner `arquivos` criado pela API |
| Orçamento (assinatura) | `orcamento-demo-rhsystem` | US$ 15 por mês | avisos por e-mail aos 50%, 80% e 100% |

Um grupo de recursos vazio, `rg-rhsystem-app`, foi criado numa das tentativas de contornar a falta de capacidade e deve ser apagado.

## Limites da assinatura de estudante e o que mudou no plano

1. **Regiões:** a política da assinatura só permite `canadacentral`, `italynorth` e `spaincentral`.
2. **MySQL só na Espanha Central:** a consulta de capacidades do MySQL Flexible Server volta vazia no Canadá Central e na Itália Norte. Todo o ambiente ficou na Espanha Central.
3. **Static Web Apps indisponível:** o serviço não existe nessas três regiões. O site roda como um app Node no mesmo plano da API (`deploy/azure/site/`), com os mesmos cabeçalhos do `staticwebapp.config.json`.
4. **Capacidade:** `No available instances to satisfy this request` ao criar B1 e B2, repetido por mais de uma hora (também com escala assíncrona e em outro grupo de recursos). O **P0v3** foi criado na primeira tentativa, com autorização do dono do projeto para o custo maior.

## Custo

Preços de varejo de 07/12/2026 (API pública de preços do Azure), em dólares:

| Peça | Por hora | Por dia |
|---|---|---|
| App Service P0v3 (Linux) | 0,089 | 2,14 |
| MySQL B1ms | 0,0199 | 0,48 |
| Armazenamento do banco (20 GB) | | 0,09 |
| Blob (centavos por GB) | | ~0 |
| **Total** | | **cerca de 2,7** |

Com o B1 em vez do P0v3 o total seria cerca de US$ 1,0 por dia. O crédito da assinatura de estudante é de US$ 100 e há uma trava: quando acaba, os serviços param e nada é cobrado no cartão.

## O que foi provado no ambiente publicado

- `GET /health` responde 200.
- A primeira subida da API aplicou **V001 a V007**: 49 tabelas (48 do sistema e `SCHEMA_VERSOES`), 36 gatilhos, 8 funções e 28 procedures. Os 7 hashes de `SCHEMA_VERSOES` são iguais aos de `Banco de Dados/Scripts/CONGELADOS.sha256`.
- O usuário próprio da API (`rhapi`) cria tabela, gatilho, função e procedure sem erro (provado antes do primeiro deploy).
- Seed de demonstração: 68 instruções, sem erro. Os exemplos (24 holerites e 1 atestado) foram enviados pela API e gravados no Blob.
- O site responde com CSP (com as URLs reais), HSTS, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy` e `Permissions-Policy`; o HTTP redireciona para HTTPS; uma rota do React dá 200 e um arquivo inexistente dá 404.
- CORS: o preflight da origem do site é aceito; o de outra origem, não.
- Login: 200 com a senha certa e 401 com a errada. O IP gravado no log de login é o público de quem chamou, não o do proxy (`ProxyReverso__ProxiesConfiaveis__0 = 169.254.0.0/16`).
- Navegador (Edge, automatizado): entrar como funcionário, F5, fechar e reabrir sem deslogar, baixar um holerite (arquivo do Blob), sair, entrar como RH e abrir o painel; **0 violações de CSP, 0 erros de console, 0 respostas 4xx ou 5xx inesperadas**.
- E-mail por SMTP do Gmail com senha de app: **25 e-mails enviados, 0 falhas** (24 de "holerite publicado" e 1 de redefinição de senha). O e-mail de redefinição chegou, com o link para o site do Azure, e as mensagens para as pessoas fictícias voltaram como falha de entrega (confirmado pelo dono do projeto).
- **Agendador:** o serviço em segundo plano roda no ambiente publicado (Always On): 60 consolidações do banco de horas, 24 publicações de holerite e as limpezas e importações de feriados estão `CONCLUIDA` em `TAREFAS_AGENDADAS`.
- **Vídeo por arquivo:** um treinamento de teste foi criado pela API, com um módulo de vídeo MP4 enviado ao Blob e publicado; como funcionário, no navegador, o vídeo carregou do Blob (`206 video/mp4`), tocou (4 s, 480×270) e **não houve violação de CSP nem erro de console**. É a prova de que o `media-src` com o endereço do Blob, montado por `preparar-site.mjs`, funciona no ambiente hospedado.
- Tempo de resposta, de um computador em Santos para o servidor na Espanha: batida de ponto (`POST /api/eu/ponto/marcacoes`) em **675 ms** (uma medição); leitura do cartão do dia em 0,59 a 0,70 s (5 medições). Sem carga.

## Observações

- **Ruído no log da API:** o log do App Service tem muitas linhas `fail: Microsoft.EntityFrameworkCore.Database.Command` (`INSERT INTO TAREFAS_AGENDADAS`). Não são falhas: o agendador insere a tarefa e trata a chave de idempotência repetida (erro `1062`) como "já existe" (`Agendador.cs`); o Entity Framework só registra o erro nesse nível. Se atrapalhar a leitura dos logs, dá para subir o nível de log de `Microsoft.EntityFrameworkCore.Database.Command` para `None`.
- **Limite de login:** várias chamadas de login seguidas, vindas do mesmo IP, esbarram nos 5 por minuto (`429`) e o formulário de entrar fica parado; é o comportamento esperado.

## Problemas encontrados

| Problema | Causa | Como foi resolvido |
|---|---|---|
| Janela de login do `az` fechada sem entrar | o seletor de contas do Windows foi cancelado | `az login --use-device-code`, com o código digitado no navegador |
| Plano B1 e B2 sem criação | falta de capacidade do Azure na Espanha Central | plano P0v3 |
| MySQL indisponível no Canadá e na Itália | a assinatura de estudante não tem a oferta nessas regiões | tudo na Espanha Central |
| Docker Desktop desligado | o motor do Docker não estava aberto | cliente MySQL em Python (`pymysql`), sem Docker |
| A página de senhas de app do Google dizia "não disponível para sua conta" | a verificação em duas etapas da conta não permitia senha de app (a causa mais comum é ela estar só com chave de acesso) | depois de ajustar a verificação em duas etapas, a página passou a funcionar e a senha foi criada |
| Senha de app colada com espaços | o Google mostra 16 letras com espaços | normalizada para 16 letras, sem ver o valor |
| Sumário do TCC ganhou uma linha e criou página em branco | o parágrafo final do campo caiu sozinho na página seguinte | espaço entre as linhas do sumário reduzido em 1 ponto |

## Estado do ambiente

**Apagado em 07/12/2026, às 22:14** (`az group delete` nos grupos `rg-rhsystem-demo` e `rg-rhsystem-app`), a pedido do dono, depois do ensaio do roteiro de 6 minutos. Conferido: 0 grupos de recursos e 0 recursos na assinatura, então não há mais custo. Ficaram só o orçamento `orcamento-demo-rhsystem` (US$ 15 por mês, é da assinatura e não cobra) e o login do `az` foi encerrado neste computador. O banco, os arquivos e os segredos do ambiente deixaram de existir; a senha de aplicativo do Gmail deve ser apagada na conta do Google.

**Para a banca:** recrie na véspera, seguindo [`passo-a-passo.md`](passo-a-passo.md) (o seed recria a demonstração em minutos), e grave de novo o vídeo de ensaio com `deploy/azure/gravar-roteiro.mjs` se quiser. Tente o plano B1 antes do P0v3 (US$ 1,0 por dia contra US$ 2,7).
