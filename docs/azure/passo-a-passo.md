# Deploy do RH System no Azure (demonstração): passo a passo

Este roteiro é o que **foi executado de verdade** em 07/12/2026 (veja `resultado-do-deploy.md`) e serve para **recriar o ambiente** (por exemplo, para a banca). Não traz nenhum segredo: chaves e senhas são geradas na hora, num arquivo fora do repositório, e nunca aparecem na tela nem no chat.

Os comandos são do Azure CLI (`az`) e rodam no Git Bash. Troque `<sufixo>` por 5 letras/números sorteados (ex.: `3uea6`): os nomes de apps e do Storage são únicos no mundo todo.

## O que sobe e quanto custa

| Peça | Nível | Para quê | Preço (varejo, 07/12/2026) |
|---|---|---|---|
| App Service Plan Linux | **P0v3** (veja "Capacidade") | roda a API e o site | US$ 0,089/h |
| Web App da **API** | runtime `DOTNETCORE:10.0` | a API e o agendador (Always On) | no plano |
| Web App do **site** | runtime `NODE:24-lts` | serve o front-end com os cabeçalhos de segurança | no plano |
| MySQL Flexible Server | Burstable **B1ms**, 8.4, 20 GB | o banco | US$ 0,0199/h + US$ 0,127/GB·mês |
| Storage Account | Standard LRS, Hot | holerites, atestados, documentos, vídeos | centavos por GB |

Total com o P0v3: **cerca de US$ 2,7 por dia** (plano 2,14 + MySQL 0,48 + armazenamento 0,09; com o B1, cerca de US$ 1,0). Crie no dia anterior, ensaie, apresente e **apague** (último passo).

## Particularidades da assinatura Azure for Students

Confira de novo, porque mudam com o tempo.

- **Regiões permitidas por política:** `canadacentral`, `italynorth` e `spaincentral` (`az policy assignment list`).
- **MySQL Flexible Server só existe para a assinatura na Espanha Central:** em Canadá Central e Itália Norte a consulta de capacidades volta vazia (`az rest --method get --url ".../providers/Microsoft.DBforMySQL/locations/<regiao>/capabilities?api-version=2023-12-30"`). **Tudo fica na Espanha Central.**
- **Static Web Apps não é permitido** (existe só em Central US, East US 2, West US 2, West Europe e East Asia). Por isso o site roda como um app Node pequeno no mesmo plano da API (`deploy/azure/site/servidor.mjs`), que entrega o build e **mantém os cabeçalhos de segurança** (CSP, HSTS...) do `front-end/public/staticwebapp.config.json`.
- **Capacidade:** em 07/12/2026 a criação do plano Basic (B1 e B2) falhou por horas com `No available instances to satisfy this request` na Espanha Central (não adiantou escala assíncrona nem outro grupo de recursos). O **P0v3** criou na hora. Tente primeiro `--sku B1` (US$ 0,018/h); se der esse erro, use `--sku P0V3`.
- **Provedores:** registre uma vez `Microsoft.DBforMySQL`, `Microsoft.Storage`, `Microsoft.Network` e `Microsoft.Insights` (`az provider register --namespace ...`).
- **Alerta de orçamento** (assinatura de estudante tem trava de crédito, mas o alerta avisa se algo ficar ligado): `az rest --method put` em `.../providers/Microsoft.Consumption/budgets/<nome>?api-version=2023-05-01` com `amount`, `timeGrain: Monthly` e `notifications` (50%, 80% e 100%, `contactEmails`). O arquivo JSON com o e-mail fica fora do repositório.

## 0. Preparar a máquina

Git, .NET SDK 10, Node 24, Azure CLI (`winget install Microsoft.AzureCLI`) e Python 3 com `pymysql` (`pip install pymysql`; é o cliente MySQL usado aqui, o Docker não é necessário). Login: `az login --use-device-code` (você digita o código em `https://login.microsoft.com/device`).

## 1. Segredos locais (fora do repositório)

Crie `azure.env` **fora da pasta do repositório** com `SUF`, `RG` (`rg-rhsystem-demo`), `LOCAL` (`spaincentral`), `MYSQL_ADMIN` (`rhadmin`), `MYSQL_ADMIN_SENHA`, `MYSQL_API_USUARIO` (`rhapi`), `MYSQL_API_SENHA` e `JWT_CHAVE`. Gere as senhas e a chave por script (módulo `secrets` do Python: 28 letras e números para as senhas, `token_urlsafe(48)` para a chave do JWT) **sem imprimir**. Carregue com `set -a; . azure.env; set +a`. Nunca dê `cat` nesse arquivo e nunca use `-o json` em comandos que devolvem segredo (`-o none`).

## 2. Grupo de recursos e armazenamento

```
az group create -n $RG -l $LOCAL
az storage account create -g $RG -n rhsys${SUF}arq -l $LOCAL --sku Standard_LRS --kind StorageV2 \
  --access-tier Hot --allow-blob-public-access false --min-tls-version TLS1_2 --https-only true
```

O contêiner `arquivos` (privado) é criado pela própria API na primeira vez que precisa.

## 3. MySQL

```
az mysql flexible-server create -g $RG -n rhsystem-mysql-$SUF -l $LOCAL --tier Burstable \
  --sku-name Standard_B1ms --version 8.4 --storage-size 20 --storage-auto-grow Enabled \
  --backup-retention 1 --admin-user $MYSQL_ADMIN --admin-password "$MYSQL_ADMIN_SENHA" \
  --public-access 0.0.0.0 --high-availability Disabled --database-name rh_system --yes -o none
```

`--public-access 0.0.0.0` libera "serviços do Azure" no firewall (a API entra por aí). Leva uns 10 minutos. Depois ajuste os parâmetros de que o esquema depende:

```
az mysql flexible-server parameter set -g $RG -s rhsystem-mysql-$SUF -n time_zone --value "-03:00"
az mysql flexible-server parameter set -g $RG -s rhsystem-mysql-$SUF -n collation_server --value utf8mb4_unicode_ci
```

Já vêm certos no Azure: `log_bin_trust_function_creators = ON`, `binlog_format = ROW` (somente leitura) e `require_secure_transport = ON` (a conexão exige TLS: `SslMode=Required`). Para mexer no banco a partir do seu PC, libere o seu IP (`az mysql flexible-server firewall-rule create ... --rule-name meu-ip-temporario`) e **remova a regra no fim**.

Crie o usuário próprio da API (não use o administrador na API), com os privilégios do plano (a Task 14):

```
ALTER DATABASE rh_system CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'rhapi'@'%' IDENTIFIED BY '<senha gerada>';
GRANT SELECT, INSERT, UPDATE, DELETE, CREATE, ALTER, DROP, INDEX, REFERENCES, TRIGGER,
      CREATE ROUTINE, ALTER ROUTINE, EXECUTE ON rh_system.* TO 'rhapi'@'%';
```

**Prove** que esse usuário cria tabela, gatilho, função e procedure (se faltar o parâmetro `log_bin_trust_function_creators`, o erro é o 1419) e apague o teste. Os gatilhos e funções ficam com esse usuário como `DEFINER`: **não troque o usuário sem recriar gatilhos e funções**.

## 4. Plano e apps

```
az appservice plan create -g $RG -n plan-rhsystem-$SUF -l $LOCAL --is-linux --sku P0V3     # ou B1
az webapp create -g $RG -p plan-rhsystem-$SUF -n rhsystem-api-$SUF  --runtime "DOTNETCORE:10.0"
az webapp create -g $RG -p plan-rhsystem-$SUF -n rhsystem-site-$SUF --runtime "NODE:24-lts"
# em cada app:
az webapp update -g $RG -n <app> --https-only true
az webapp config set -g $RG -n <app> --always-on true --http20-enabled true --min-tls-version 1.2 --ftps-state Disabled
az webapp log config -g $RG -n <app> --application-logging filesystem --level information --docker-container-logging filesystem
```

## 5. Configuração da API

Monte um JSON `[{"name":..., "value":..., "slotSetting":false}, ...]` por script (os valores secretos vêm do `azure.env` e da connection string do Storage, `az storage account show-connection-string`), grave com `az webapp config appsettings set -g $RG -n rhsystem-api-$SUF --settings @arquivo.json -o none` e **apague o arquivo**. Chaves:

| Chave | Valor |
|---|---|
| `ConnectionStrings__Padrao` | `Server=rhsystem-mysql-<sufixo>.mysql.database.azure.com;Port=3306;Database=rh_system;User ID=rhapi;Password=<segredo>;SslMode=Required` |
| `Jwt__Chave` | a chave gerada (32 bytes ou mais) |
| `Cors__OrigensPermitidas__0` e `App__UrlDoFront` | `https://rhsystem-site-<sufixo>.azurewebsites.net` |
| `Database__AplicarScriptsAoIniciar` | `true` (aplica V001 a V007 ao subir) |
| `Database__ServerVersion` | `8.4.0` |
| `ProxyReverso__Habilitado` | `true` |
| `ProxyReverso__ProxiesConfiaveis__0` | `169.254.0.0/16` (faixa interna da plataforma; veja a prova no passo 9) |
| `Armazenamento__ConexaoBlob` | a connection string do Storage (segredo) |
| `Armazenamento__SomenteHttps` | `true` |
| `Documentacao__Habilitada` | `false` |
| `Email__EnvioAtivo` | `false` até configurar o e-mail (passo 10) |

## 6. Publicar a API

```
dotnet publish back-end/src/RHSystem.Api -c Release -o <pasta>      # apague appsettings.Development.json da pasta
# zipe o conteúdo da pasta (caminhos com "/") e publique:
az webapp deploy -g $RG -n rhsystem-api-$SUF --src-path api.zip --type zip --track-status false
curl https://rhsystem-api-$SUF.azurewebsites.net/health        # {"status":"ok"} (espere 1 ou 2 minutos)
```

Na primeira subida a API aplica V001 a V007. Confira no banco: `SELECT VERSAO FROM SCHEMA_VERSOES` (7 linhas), **49 tabelas** (48 do sistema + `SCHEMA_VERSOES`), 36 gatilhos, 8 funções e 28 procedures. Os hashes de `SCHEMA_VERSOES` são os de `Banco de Dados/Scripts/CONGELADOS.sha256`.

## 7. Dados de demonstração

```
python <cliente-mysql> ... "Banco de Dados/Demo/seed_demo.sql"       # 68 instruções, depois da API ter aplicado os scripts
RHSYSTEM_DEMO_SENHA='Demo#RH2026' dotnet run --project back-end/tools/RHSystem.Demo.Exemplos -- --url https://rhsystem-api-<sufixo>.azurewebsites.net
```

A segunda linha envia 24 holerites e 1 atestado pela API (prova o Blob de verdade). **A senha `Demo#RH2026` é pública: depois da banca o ambiente é apagado.**

## 8. Publicar o site

```
VITE_API_URL=https://rhsystem-api-<sufixo>.azurewebsites.net VITE_MOCKS=nao npm --prefix front-end run build
node deploy/azure/preparar-site.mjs --api https://rhsystem-api-<sufixo>.azurewebsites.net \
     --blob https://rhsys<sufixo>arq.blob.core.windows.net --saida <pasta>
# zipe a pasta e publique:
az webapp config appsettings set -g $RG -n rhsystem-site-$SUF --settings SCM_DO_BUILD_DURING_DEPLOYMENT=false -o none
az webapp config set -g $RG -n rhsystem-site-$SUF --startup-file "npm start"
az webapp deploy -g $RG -n rhsystem-site-$SUF --src-path site.zip --type zip --track-status false
```

`preparar-site.mjs` troca as URLs de mentira da política de segurança (`api.exemplo.test`, `armazenamento.exemplo.test`) pelas reais **sem editar** o `staticwebapp.config.json` (travado por teste). Testes: `node --test "deploy/azure/*.test.mjs" "deploy/azure/site/*.test.mjs"`.

## 9. Verificar

- `https://<site>/` devolve 200 com `Content-Security-Policy`, `Strict-Transport-Security`, `X-Frame-Options`, `X-Content-Type-Options`, `Referrer-Policy` e `Permissions-Policy`; `/entrar` (rota do React) devolve 200; um arquivo inexistente em `/assets/` devolve 404; `http://` redireciona para `https://`.
- CORS: o preflight de `OPTIONS /api/auth/entrar` com `Origin` do site volta com `Access-Control-Allow-Origin` do site; com outra origem volta **sem** o cabeçalho.
- `POST /api/auth/entrar` com `lucas.pereira@rhsystem-demo.example` e a senha da demonstração devolve 200; com senha errada, 401.
- **O IP do login não pode ser o do proxy:** baixe o log (`az webapp log download`) e procure `Tentativa de login vinda do IP`: tem de ser o IP público de quem chamou, nunca `169.254.x.x`. Se for, o limite de login virou global: corrija `ProxyReverso__ProxiesConfiaveis__0`.
- No navegador (foi automatizado com o Playwright): entrar, **F5 e fechar e reabrir não deslogam**, baixar um holerite (arquivo do Blob), sair, entrar como RH, painel abre; **0 violações da política de segurança, 0 erros de console, 0 respostas 4xx/5xx** inesperadas.

## 10. E-mail (Gmail com senha de app)

O e-mail sai por SMTP. Com o Gmail: na conta do Google ligue a verificação em duas etapas e gere uma **senha de app**. **A senha de app só é digitada no portal do Azure** (App Service da API, Configuração, Variáveis de ambiente), nunca no chat nem no repositório. Chaves:

| Chave | Valor |
|---|---|
| `Email__EnvioAtivo` | `true` |
| `Email__Remetente` | o endereço Gmail |
| `Email__Smtp__Servidor` | `smtp.gmail.com` |
| `Email__Smtp__Porta` | `587` |
| `Email__Smtp__Seguranca` | `StartTls` |
| `Email__Smtp__Usuario` | o endereço Gmail |
| `Email__Smtp__Senha` | a senha de app (**só no portal**) |

As pessoas fictícias (`...@rhsystem-demo.example`) não existem: o envio para elas falha ou devolve, como a demonstração quer mostrar. Para revogar, apague a senha de app na conta do Google.

## 11. Congelamento dos scripts

Depois do primeiro deploy bom, os scripts V001 a V007 ficam congelados: o hash de cada um (SHA-256 do conteúdo sem BOM e com CRLF trocado por LF, o mesmo cálculo do executor) está em `Banco de Dados/Scripts/CONGELADOS.sha256`, conferido contra a tabela `SCHEMA_VERSOES` do banco do Azure (os 7 batem). **Nenhum script aplicado pode mais ser editado** (a API deixa de subir): toda mudança é um script novo.

## 12. Apagar tudo (obrigatório depois da banca)

```
az group delete --name rg-rhsystem-demo --yes --no-wait
```

Isso apaga o plano, os dois apps, o MySQL e o Storage; **antes**, guarde o que quiser (o seed recria a demonstração em minutos). Depois: apague a regra de firewall do seu IP (some junto com o servidor), a senha de app do Gmail, e confira em Cost Management, depois de 24 horas, se o gasto caiu a zero. O orçamento de alerta fica (é da assinatura). Veja também `docs/demo/custos-e-como-desligar.md`.
