# Capitulos 6 e 7: desenvolvimento e telas do sistema
import os
from lib import *
from PIL import Image

# (tag do contrato, operacoes, o que cobre)
OPERACOES = [
    ('Formulários', 32, 'Criar, publicar, encerrar e reabrir formulários; perguntas; respostas; resultado e exportação'),
    ('Treinamentos', 28, 'Catálogo, módulos, público, inscrição, progresso e acompanhamento por pessoa'),
    ('Férias', 17, 'Saldo, pedido, análise em duas etapas, sugestão de datas, calendário da equipe'),
    ('Advertências', 14, 'Registro, ciência, contestação e resposta; visões do RH, do gestor e da própria pessoa'),
    ('Cadastros de apoio', 13, 'Cargos, setores, gestores e benefícios (catálogo)'),
    ('Avisos', 13, 'Rascunho, publicação, agendamento, expiração, leitura e lembretes'),
    ('Colaboradores', 11, 'Cadastro, ficha, edição, desligamento, readmissão e busca'),
    ('Pedidos de ajuste de ponto', 11, 'Pedido do funcionário, análise do gestor e do RH'),
    ('Benefícios', 11, 'Vitrine, adesão, dependentes, trajeto do vale-transporte e análise do RH'),
    ('Ponto', 10, 'Batidas do dia, espelho, exportação e correção pelo RH'),
    ('Atestados', 8, 'Envio, validação e recusa'),
    ('Painéis', 8, 'Início do funcionário, do gestor e do RH, pendências e presença'),
    ('Holerites', 7, 'Publicação individual e em lote, nova versão, consulta e download'),
    ('Documentos do colaborador', 6, 'Anexos da ficha e documentos pedidos à pessoa'),
    ('Pagamento', 5, 'Dia de pagamento e exceções por mês'),
    ('Autenticação', 4, 'Entrar, renovar a sessão, sair e trocar a senha'),
    ('Usuários do sistema', 4, 'Contas de acesso, perfis e inativação'),
    ('Senha e convite', 4, 'Convite de primeiro acesso e redefinição de senha'),
    ('Auditoria', 3, 'Consulta do log, detalhe das mudanças e exportação'),
    ('Importação', 3, 'Planilha modelo, prévia com erros e confirmação'),
    ('Feriados', 3, 'Feriados da empresa e do município'),
    ('Certificados', 3, 'Emissão, download e conferência pública do código'),
    ('Empresa', 2, 'Dados e configuração da empresa'),
    ('Banco de horas', 2, 'Saldo e extrato'),
    ('Formulário público', 2, 'Candidatura por link, sem login'),
    ('Operação', 1, 'Verificação de saúde (GET /health)'),
    ('Aniversariantes', 1, 'Aniversários e tempo de casa dos próximos dias'),
]

SCRIPTS = [
    ['V001', 'Esquema inicial', 'Cria as 48 tabelas, com chaves primárias, estrangeiras, restrições UNIQUE e CHECK e índices.'],
    ['V002', 'Gatilhos', 'Cria os 36 gatilhos (triggers) que validam regras que um CHECK não alcança.'],
    ['V003', 'Funções', 'Cria as 8 funções de cálculo (horas do ponto, saldo do banco de horas, tempo de empresa, avisos não lidos, entre outras).'],
    ['V004', 'Refresh tokens', 'Cria REFRESH_TOKENS, para as sessões renovadas e revogáveis (só o hash do token é guardado).'],
    ['V005', 'Níveis de acesso iniciais', 'Insere os três níveis de acesso: Funcionário, Funcionário Gestor e RH.'],
    ['V006', 'Quem do RH registrou a advertência', 'Acrescenta ADVERTENCIAS.ID_FUNCIONARIO_RH, para o RH saber qual pessoa registrou (decisão do dono do projeto).'],
    ['V007', 'Procedures', 'Cria as 28 procedures transacionais dos fluxos principais.'],
]

DIVERGENCIAS = [
    ('Banco de dados', 'PostgreSQL ou outro SGBD relacional (texto original)', 'MySQL 8.4, tabelas InnoDB', 'Atendido: a escolha foi registrada no capítulo 5'),
    ('Front-end', 'HTML, CSS e JavaScript, com framework opcional (texto original); Flutter, Dart e MVVM com Riverpod (requisitos RNF05 e RNF09)', 'Site em React 19 e TypeScript, organizado por funcionalidade', 'Parcial: é um site para navegador de computador; não há aplicativo Android ou iOS'),
    ('Hospedagem', 'Nuvem (Azure), com HTTPS', 'Demonstração no Azure App Service (Espanha Central), com HTTPS, MySQL e armazenamento gerenciados e e-mail por SMTP; desenvolvimento local com Docker', 'Atendido com ressalvas: o ambiente é de demonstração (instância única, banco sem alta disponibilidade, sem domínio próprio, backup não testado); o site não pôde usar o Static Web Apps, vetado pela assinatura de estudante, e roda como aplicativo Node'),
    ('Senhas', 'Hash BCrypt (RNF04)', 'Hash PBKDF2 (PasswordHasher do ASP.NET Core)', 'Atendido com mudança: as senhas nunca ficam em texto'),
    ('Perfis de acesso', 'Colaborador, Gestor, RH e Admin', 'Funcionário, Gestor e RH', 'Parcial: o RH tem o acesso global; não existe o perfil Admin'),
    ('Ponto offline', 'Batida guardada no aparelho (SQLite) e enviada ao voltar a conexão (RF08, RN05)', 'Registro só com a API disponível', 'Não implementado'),
    ('Código do colaborador', 'FUNC-0001 (RF05, RN10)', 'Matrícula numérica sequencial, como 00015', 'Parcial: é única e sequencial, mas em outro formato'),
    ('Advertências', 'Semáforo e régua automática de consequências (RF13, RF14, RN06, RN07)', 'Registro, ciência, contestação, resposta e histórico', 'Parcial: o semáforo e a régua não foram implementados'),
    ('Clima', 'Termômetro diário e alerta confidencial (RF19, RN08)', 'Pesquisa de clima como formulário (inclusive anônimo)', 'Parcial: não há registro diário nem alerta'),
    ('Horas extras', 'Alerta ao gestor acima de 2 horas extras no dia (RN01)', 'Cálculo de horas e banco de horas, sem alerta', 'Não implementado'),
    ('Treinamentos', 'Nota de cada colaborador (RF16)', 'Conclusão por módulos concluídos, sem nota e sem prova', 'Parcial: decisão do dono do projeto em 29/10/2026'),
    ('Menu lateral', 'Somente ícones (RNF08)', 'Menu de texto, agrupado por área e por perfil', 'Parcial: escolha de usabilidade, com a logo no topo'),
    ('Banco de dados (tamanho)', '24 tabelas', '48 tabelas', 'Ampliado: as 24 tabelas novas atendem necessidades que só apareceram no desenvolvimento'),
    ('Disponibilidade', '99,9% de uptime (RNF02)', 'Não medida', 'Não avaliado: o ambiente publicado é de demonstração, com instância única, e o tempo no ar não foi medido'),
]

# telas: (arquivo, legenda, recortar menu?)
def _recorte(ctx, arquivo, caixa=None, sem_menu=True):
    origem = os.path.join(ctx['telas'], arquivo)
    destino_dir = os.path.join(ctx['tmp'], 'recortes')
    os.makedirs(destino_dir, exist_ok=True)
    destino = os.path.join(destino_dir, arquivo)
    im = Image.open(origem)
    w, h = im.size
    if caixa:
        im = im.crop(caixa)
    elif sem_menu:
        im = aparar_fundo(im.crop((232, 0, w - 4, h)))
    im.save(destino)
    return destino


def _tela(m, ctx, arquivo, legenda, completa=False, caixa=None, largura=15.9, altura_max=12.0):
    caminho = _recorte(ctx, arquivo, caixa=caixa, sem_menu=not completa)
    m.figura(caminho, largura, legenda, 'Fonte: captura da aplicação em execução, com dados fictícios de demonstração.', altura_max_cm=altura_max)


def _secao(m, titulo, objetivo, perfis, funcs, casos=None):
    m.h2(titulo)
    m.p('**Objetivo:** ' + objetivo)
    m.p('**Quem usa:** ' + perfis, manter=True)
    m.p('**Funcionalidades:**', manter=True)
    m.lista(funcs)
    if casos:
        m.p('**Comprovação:** ' + casos)


def construir(m, ctx):
    # ------------------------------------------------------------ 6
    m.h1('6. DESENVOLVIMENTO')
    m.p('O desenvolvimento consistiu na implementação das funcionalidades definidas nos requisitos e validadas por meio dos modelos de dados e dos protótipos. A construção foi feita em módulos, chamados de fatias, de modo que cada módulo foi construído, testado e integrado antes do seguinte. Este capítulo descreve o que foi construído em cada camada e, ao final, compara o resultado com o que havia sido planejado.')

    m.h2('6.1. Front-end')
    m.p('O front-end é o site pelo qual funcionários, gestores e RH usam o sistema. Foi feito em **React 19 e TypeScript**, empacotado pelo **Vite**, com estilos em **Tailwind CSS** e componentes acessíveis da biblioteca **Base UI**. Os dados vêm da API por meio do **TanStack Query**, com um cliente tipado gerado a partir do contrato OpenAPI, e os formulários são validados com **React Hook Form e Zod**, com mensagens em português.')
    m.p('O código fica em front-end/src e se divide em três partes: **app** (rotas, menu lateral, guardas de sessão e de perfil), **features** (uma pasta por funcionalidade: advertências, auditoria, autenticação, avisos, benefícios, cadastros, colaboradores, documentos, equipe, férias, formulários, holerites, importação, painel, ponto e treinamentos) e **shared** (componentes de interface, formulários, formatação de dados e cliente da API).')
    m.p('As rotas se organizam por perfil: tudo que começa com /rh é só do RH, /gestor é só do gestor e /eu é de qualquer perfil, com as telas pessoais. Existem ainda as páginas públicas, sem menu: entrar, esqueci minha senha, definir senha (convite), formulário público do candidato e conferência de certificado. Quem não está logado é levado à tela de login, e quem abre uma rota de outro perfil vê um aviso de falta de permissão no lugar do conteúdo (caso de teste CT12). O menu lateral muda conforme o perfil, e o RH e o gestor também têm o grupo “Meu espaço”, com as telas pessoais.')
    m.p('As telas seguem os protótipos do Figma (numerados de 00 a 60), mais algumas telas que só foram detalhadas durante a construção, como a lista de pendências do RH e os pedidos de férias e de benefícios. O layout foi pensado para telas de 1280 pixels ou mais; não há desenho para celular.')
    m.p('Para o front-end existem **1.270 testes automatizados, em 126 arquivos** (Vitest, Testing Library e MSW, que simula a API). Além dos testes de cada tela, há testes que conferem a matriz de perfis (quem acessa o quê), o contraste das cores, a cobertura das rotas do contrato e a ausência de textos proibidos. A tipagem (tsc), o ESLint e o Prettier são executados sem erros.')

    m.h2('6.2. Back-end')
    m.p('O back-end é uma API REST em **C# com ASP.NET Core (.NET 10)**, organizada em quatro projetos: **Api** (rotas, autenticação, perfis e tratamento de erros), **Application** (um caso de uso por operação), **Domain** (entidades e regras puras) e **Infrastructure** (Entity Framework Core, MySQL, armazenamento de arquivos, envio de e-mails e tarefas agendadas). A API publica **226 operações**, descritas no contrato OpenAPI.')
    m.p(f'As operações estão distribuídas conforme a Tabela {m.n_tab + 1}, agrupadas pelas etiquetas do próprio contrato.', manter=True)
    assert sum(n for _, n, _ in OPERACOES) == 226
    m.tabela(['Grupo do contrato', 'Operações', 'O que cobre'], [[a, str(b), c] for a, b, c in OPERACOES], [4.0, 2.0, 9.9], tamanho=9, titulo='Operações da API por grupo do contrato (226 no total)', centralizar=(1,))
    m.p('Pontos que merecem destaque na implementação:', manter=True)
    m.lista([
        '**Segurança:** autenticação por token JWT, senhas com hash PBKDF2, autorização por perfil nas rotas (403 para perfil errado e 401 sem login), limite de 5 tentativas de login por minuto por IP e, na candidatura pública, limite por IP e verificação Cloudflare Turnstile.',
        '**Erros padronizados:** toda recusa de negócio volta com um código estável (por exemplo, PONTO_SEQUENCIA_MUDOU, com status 409) e uma mensagem em português, que o site mostra ao usuário.',
        '**Arquivos:** holerites, documentos, atestados e certificados ficam em um armazenamento de objetos (Azure Blob Storage; Azurite no desenvolvimento) e são entregues por link temporário.',
        '**E-mails:** convites, redefinição de senha, resultados de pedidos e lembretes entram em uma fila (FILA_EMAILS) e são enviados por um serviço em segundo plano, com novas tentativas em caso de falha.',
        '**Tarefas em segundo plano:** um agendador executa 13 tipos de tarefa guardados em TAREFAS_AGENDADAS: consolidar o banco de horas, efetivar desligamentos agendados, atualizar férias, incluir admitidos em treinamentos, importar e repetir feriados, enviar lembretes de formulário e fazer a limpeza de arquivos órfãos, e-mails, tarefas, tokens de senha, importações vencidas e candidatos vencidos.',
        '**Auditoria:** as ações relevantes (entrar, criar, alterar, baixar arquivo, enviar e-mail, acesso negado) são gravadas em AUDITORIA_EVENTOS, com data, perfil, canal e IP, e as mudanças campo a campo em AUDITORIA_MUDANCAS.',
        '**Datas e horas:** a API trabalha em português do Brasil e no fuso de Brasília; os instantes são guardados em UTC.',
    ])

    m.h2('6.3. Banco de Dados')
    m.p(f'O esquema do banco é criado por sete scripts SQL versionados (Banco de Dados/Scripts), descritos na Tabela {m.n_tab + 1}. A API aplica os scripts pendentes ao iniciar, guarda o hash de cada um na tabela SCHEMA_VERSOES e se recusa a iniciar se um script já aplicado tiver sido alterado. Assim, o banco de qualquer pessoa que rode o projeto fica idêntico ao dos testes.')
    m.tabela(['Script', 'Nome', 'O que faz'], SCRIPTS, [1.6, 4.4, 9.9], tamanho=9, titulo='Scripts de criação do banco de dados', coluna_id=True)
    m.p('Além dos scripts, o repositório guarda o **DER gerado automaticamente** a partir deles (Banco de Dados/Modelagem), um arquivo de **validação de consistência** (consultas que devem retornar zero linhas, para inconsistências que as restrições não impedem) e um **seed de demonstração**, que enche um banco novo com uma empresa fictícia: pessoa de RH, gestores, funcionários, ponto de dois meses, férias, benefícios, avisos, formulários, treinamentos, uma advertência e a data de pagamento. É esse seed que alimenta as capturas de tela e os casos de teste deste documento.')

    m.h2('6.4. Contrato da API')
    m.p('O elo entre o front-end e o back-end é o **contrato OpenAPI 3.1** (contrato/openapi.yaml, versão 0.3.0). Ele foi escrito antes da implementação, descreve as 226 operações, os formatos de entrada e saída e os códigos de erro, e é a fonte de verdade: o front-end gera seus tipos a partir dele, os dados simulados dos testes do front-end seguem os exemplos do contrato e um teste do back-end compara o documento publicado pela API com o contrato. O contrato é validado (esquema e exemplos) e tem um registro de mudanças. Isso permitiu que o front-end e o back-end fossem construídos de forma independente e se encontrassem sem divergências.')

    m.h2('6.5. Processo e qualidade')
    m.p('O código está em um repositório no GitHub, com **34 pull requests** integrados até esta versão do documento, um por entrega. O trabalho foi planejado antes de ser feito (planos de back-end e de front-end no próprio repositório) e dividido em fatias, e a qualidade foi tratada em várias frentes:', manter=True)
    m.lista([
        '**Testes automatizados:** back-end com **4.463 testes** (151 de domínio, 1.299 de aplicação e 3.013 de integração, que sobem um MySQL real em contêiner e aplicam os mesmos scripts) e front-end com **1.270 testes**. Todos passam.',
        '**Controle de mutação:** para verificar se os testes realmente detectam defeitos, o código foi alterado de propósito (mutações) e conferiu-se se algum teste falhava; os mutantes que sobreviveram viraram testes novos.',
        '**Revisão por fatia:** antes de cada fatia ser integrada, o conjunto passou por uma revisão independente, e o que foi achado foi corrigido ou registrado como pendência.',
        '**Registro de decisões:** as 425 decisões tomadas durante o back-end, com o custo de cada uma se estiver errada, estão no relatório final do back-end (docs/relatorio-final-do-back-end.md).',
        '**Limitações declaradas:** o repositório mantém uma lista do que o sistema não faz (docs/demo/limitacoes.md), da qual este documento aproveita o que é relevante.',
    ])
    m.p('Durante a execução dos casos de teste do capítulo 8, o caso CT08 reprovou na primeira execução e revelou um defeito real no front-end: as respostas de um formulário e os itens do envio de holerites em lote iam ao servidor como arquivo, e não como texto, e a API as recusava. O defeito foi corrigido em um pull request próprio e o caso foi executado de novo e aprovado. Os testes automatizados do front-end não o detectavam porque a API simulada lê o formulário já reconstruído; o teste novo confere o tipo de cada parte do envio.')

    m.h2('6.6. Divergências entre o planejado e o construído')
    m.p(f'A Tabela {m.n_tab + 1} reúne as principais diferenças entre o que foi planejado na Entrega Parcial 1 e o que foi construído. O estado de cada requisito está nas tabelas do capítulo 2; aqui estão as que mudam a natureza da solução.')
    m.tabela(['Assunto', 'Planejado', 'Construído', 'Situação'], [list(x) for x in DIVERGENCIAS], [2.9, 4.4, 4.0, 4.6], tamanho=9, titulo='Principais divergências entre o planejado e o construído')

    # ------------------------------------------------------------ 7
    m.h1('7. TELAS DO SISTEMA')
    m.p('As telas do sistema representam as funcionalidades da Aplicação Automatizada de Recursos Humanos e seguem os protótipos elaborados no Figma. Cada seção apresenta o objetivo da tela, quem a utiliza, as funcionalidades e capturas da aplicação **em execução**, feitas no ambiente de testes com dados fictícios. Quando uma tela aparece sem registros, a captura mostra o estado vazio, que é o comportamento real do sistema para aquele usuário.')

    _secao(m, '7.1. Tela de Login',
           'permitir que os usuários acessem a aplicação por meio de suas credenciais, garantindo que as funcionalidades restritas sejam disponibilizadas somente após a autenticação.',
           'todos os perfis; é a tela pública de entrada.',
           [
               'Informar e-mail e senha e validar as credenciais.',
               'Em caso de falha, mostrar a mensagem “E-mail ou senha inválidos.”, a mesma para e-mail inexistente e para senha errada, para não revelar quais e-mails existem.',
               'Limitar as tentativas a 5 por minuto por IP.',
               'Levar o usuário à tela inicial do seu perfil depois de entrar: o funcionário e o gestor ao início pessoal, e o RH ao painel.',
               'Recuperar a senha pela opção “Esqueci minha senha”, que envia um link por e-mail; o primeiro acesso também é feito por um convite enviado por e-mail.',
               'Renovar a sessão automaticamente (o acesso dura 15 minutos e a renovação, 7 dias) e permitir sair e trocar a senha pelo menu.',
           ],
           'casos de teste CT01 e CT02.')
    _tela(m, ctx, '01-login.png', 'Tela de login', caixa=(480, 160, 960, 740), largura=8.2, altura_max=11.0)

    m.h2('7.2. Painel Principal')
    m.p('**Objetivo:** apresentar uma visão geral da aplicação e facilitar o acesso aos módulos disponíveis para cada usuário.')
    m.p('**Quem usa:** cada perfil tem o seu painel e o seu menu lateral.', manter=True)
    m.p('**Funcionalidades:**', manter=True)
    m.lista([
        '**Menu lateral por perfil.** O funcionário vê “Seu dia a dia”, “Comunicação” e “Você na empresa”; o gestor soma o grupo “Seu setor”; o RH vê “Visão geral”, “Pessoas”, “Rotina”, “Sistema” e “Meu espaço”.',
        '**Painel do RH:** pendências esperando revisão (férias, benefícios, ajustes de ponto, atestados e admissões com documentos pendentes) com o botão “Revisar”, próximos aniversários, presença de hoje, treinamentos em andamento, últimas alterações do log de auditoria, busca de colaborador e atalhos para publicar aviso e adicionar colaborador.',
        '**Início do funcionário:** ponto de hoje com as batidas e os botões de registrar, pedir ajuste e enviar atestado; banco de horas; férias disponíveis; próximo pagamento; benefícios e avisos.',
        '**Painel da equipe (gestor):** situação da equipe hoje, pedidos esperando a aprovação do gestor (férias e ajustes de ponto) e o calendário de férias da equipe.',
    ])
    _tela(m, ctx, '02-painel-rh.png', 'Painel principal do perfil RH', completa=True)
    _tela(m, ctx, '30-func-inicio.png', 'Tela inicial do perfil Funcionário', completa=True)
    _tela(m, ctx, '20-gestor-painel-equipe.png', 'Painel da equipe do perfil Gestor', completa=True)

    _secao(m, '7.3. Cadastro de Funcionários',
           'permitir o gerenciamento dos dados pessoais e funcionais dos funcionários.',
           'RH. O gestor vê a ficha da sua equipe, sem CPF e com o telefone mascarado.',
           [
               'Listar os colaboradores por situação (ativos, em admissão e inativos), com busca por nome, CPF ou matrícula e filtros por setor e tipo de contrato.',
               'Cadastrar um novo colaborador (dados pessoais, cargo, setor, gestor, contrato e acesso); o sistema gera a matrícula e envia por e-mail o convite para a pessoa definir a senha.',
               'Importar vários colaboradores por planilha: planilha modelo, prévia com os erros por linha e coluna e confirmação “tudo ou nada”.',
               'Abrir a ficha em um painel lateral, com as abas Dados, Ponto, Férias, Holerites, Documentos e Advertências.',
               'Atualizar os dados, agendar o desligamento para uma data futura e readmitir.',
               'Enviar holerites em lote pela lista (veja a seção 7.8).',
           ],
           'casos de teste CT03 e CT04.')
    _tela(m, ctx, '03-colaboradores.png', 'Lista de colaboradores (RH)')
    _tela(m, ctx, '04-ficha-colaborador.png', 'Ficha do colaborador, aba Dados (RH)')
    _tela(m, ctx, '05-cadastrar-colaborador.png', 'Cadastro de um novo colaborador (RH)')

    _secao(m, '7.4. Controle de Ponto',
           'disponibilizar as informações relacionadas aos registros de jornada e ao banco de horas dos funcionários.',
           'o funcionário registra o próprio ponto; o gestor acompanha a sua equipe; o RH acompanha todos.',
           [
               '**Funcionário:** registrar a próxima batida do dia com um botão (entrada, saída para o intervalo, retorno e saída), sempre com a hora do servidor; consultar o espelho do mês, o banco de horas e o extrato; pedir o ajuste de uma batida, com justificativa; enviar atestado.',
               '**Gestor:** ver quem está trabalhando, de férias ou sem registro hoje, com as horas e o banco de horas de cada pessoa; analisar os pedidos de ajuste da equipe (aprovar ou recusar); consultar o espelho de cada pessoa e os atestados da equipe.',
               '**RH:** consultar o espelho de qualquer colaborador por período; decidir os pedidos de ajuste na segunda etapa e corrigir batidas; validar ou recusar atestados; manter os feriados; exportar o ponto do mês (CSV) para a folha e o espelho em PDF.',
               'O sistema calcula as horas do dia pela carga horária do cargo e consolida diariamente o banco de horas.',
           ],
           'casos de teste CT05 e CT06.')
    _tela(m, ctx, '31-func-meu-ponto.png', 'Meu ponto (Funcionário)')
    _tela(m, ctx, '06-rh-ponto-e-feriados.png', 'Ponto e feriados (RH)')
    _tela(m, ctx, '21-gestor-ponto-equipe.png', 'Ponto da equipe (Gestor)')

    _secao(m, '7.5. Treinamentos e Certificados',
           'permitir o gerenciamento dos treinamentos e o acompanhamento da participação dos funcionários.',
           'o RH cadastra e acompanha; o funcionário faz os treinamentos; o gestor acompanha o seu setor.',
           [
               '**RH:** ver os treinamentos em indicadores e abas por situação (em andamento, agendados, rascunhos e encerrados); criar um treinamento por um assistente de quatro etapas (detalhes, conteúdo, certificado e publicação); definir o público e se é obrigatório; ver quem fez e quanto cada pessoa concluiu.',
               '**Funcionário:** consultar os treinamentos disponíveis, em andamento e concluídos; fazer o treinamento por módulos (vídeo, texto, link ou PDF); acompanhar o progresso.',
               'Ao concluir o último módulo, o sistema emite o certificado, com um código de validação; a pessoa baixa o PDF e qualquer pessoa pode conferir o código em uma página pública.',
           ],
           'caso de teste CT07.')
    _tela(m, ctx, '07-rh-treinamentos.png', 'Treinamentos (RH)')
    _tela(m, ctx, '32-func-treinamentos.png', 'Meus treinamentos (Funcionário)')

    _secao(m, '7.6. Formulários',
           'permitir a criação de formulários internos e o gerenciamento das perguntas e respostas registradas.',
           'o RH cria e analisa; funcionários e gestores respondem; candidatos respondem por link público.',
           [
               '**RH:** criar formulários por tipo (entrevista, admissão, avaliação, pesquisa e sugestão) em um assistente de quatro etapas (detalhes, perguntas, verificação e publicação); definir a ordem e a obrigatoriedade das perguntas e o tipo de resposta; escolher quem responde; ver quem respondeu e o resultado por pergunta; exportar em CSV.',
               'Formulários anônimos: o sistema guarda que a pessoa participou, mas não liga a participação às respostas.',
               'Formulário por link, sem login, para candidatos, com verificação anti-robô e envio de currículo.',
               '**Funcionário e gestor:** ver os formulários para responder, disponíveis e respondidos, preencher e consultar as próprias respostas; o gestor também faz as avaliações da equipe.',
           ],
           'caso de teste CT08.')
    _tela(m, ctx, '08-rh-formularios.png', 'Formulários (RH)')
    _tela(m, ctx, '33-func-formularios.png', 'Meus formulários (Funcionário)')

    _secao(m, '7.7. Benefícios',
           'organizar os benefícios cadastrados e suas associações aos funcionários.',
           'o funcionário consulta e pede; o RH cadastra os benefícios e analisa os pedidos.',
           [
               '**Funcionário:** ver os benefícios que já tem, os disponíveis para pedir (“Quero aderir”) e o andamento dos pedidos; incluir dependentes nos planos que aceitam; informar e atualizar o trajeto do vale-transporte.',
               '**RH:** manter o catálogo de benefícios (em Cadastros); analisar os pedidos, com filtro por situação e benefício, e aprovar ou recusar. Um benefício só fica ativo depois de aprovado.',
           ],
           'caso de teste CT09.')
    _tela(m, ctx, '34-func-beneficios.png', 'Benefícios (Funcionário)')
    _tela(m, ctx, '13-rh-pedidos-beneficios.png', 'Pedidos de benefícios (RH)')

    _secao(m, '7.8. Holerites',
           'organizar e disponibilizar os registros de holerites dos funcionários.',
           'o RH publica; o funcionário consulta e baixa os seus.',
           [
               '**Funcionário:** consultar os holerites por ano e tipo, com a data de publicação, e baixar o PDF; cada pessoa só alcança os próprios holerites.',
               '**RH:** enviar o holerite de uma pessoa pela aba Holerites da ficha, enviar em lote pela lista de colaboradores, agendar a publicação e substituir um holerite por uma nova versão.',
               'O arquivo é entregue por um link temporário, e o download fica registrado no log de auditoria.',
           ],
           'caso de teste CT10.')
    _tela(m, ctx, '35-func-holerites.png', 'Holerites (Funcionário)')
    _tela(m, ctx, '04-ficha-holerites.png', 'Ficha do colaborador, aba Holerites (RH)')

    _secao(m, '7.9. Avisos Internos',
           'centralizar a divulgação de comunicados internos e permitir o acompanhamento de suas visualizações.',
           'o RH publica; todos os perfis leem.',
           [
               '**RH:** criar o aviso como rascunho, publicar na hora ou agendar; definir expiração e destaque; ver quem já viu o aviso e enviar lembrete por e-mail a quem não viu.',
               '**Funcionário e gestor:** consultar os avisos (abas “Todos” e “Não lidos”), com o título, o conteúdo e as datas; ao abrir um aviso, a visualização é registrada.',
           ],
           'caso de teste CT11.')
    _tela(m, ctx, '09-rh-avisos.png', 'Avisos (RH)')
    _tela(m, ctx, '36-func-avisos.png', 'Avisos (Funcionário)')

    _secao(m, '7.10. Advertências',
           'permitir o gerenciamento das advertências aplicadas aos colaboradores.',
           'o RH e o gestor (da própria equipe) registram; o funcionário consulta, dá ciência e contesta.',
           [
               'Registrar a advertência com tipo, motivo e descrição.',
               'O colaborador vê as suas advertências, dá ciência e pode contestar; o RH responde à contestação.',
               'O histórico de cada pessoa fica na aba Advertências da ficha. O sistema não calcula o semáforo nem aplica a régua de consequências (seção 6.6).',
           ])
    _tela(m, ctx, '10-rh-advertencias.png', 'Advertências (RH)')
    _tela(m, ctx, '38-func-advertencias.png', 'Minhas advertências (Funcionário, sem registros para este usuário)')

    _secao(m, '7.11. Férias',
           'controlar o saldo, o pedido e a aprovação das férias dos colaboradores.',
           'o funcionário pede; o gestor aprova em uma primeira etapa; o RH confirma e registra.',
           [
               'O funcionário vê o saldo de dias e o período aquisitivo, e faz o pedido; o sistema confere as regras (duração, partes, antecedência e sobreposição).',
               'O gestor aprova, recusa ou sugere outra data, e vê o calendário de férias da equipe; se o gestor está ausente ou o setor não tem gestor, o pedido passa ao RH.',
               'O RH confirma os pedidos e também registra férias na ficha do colaborador.',
           ])
    _tela(m, ctx, '37-func-ferias.png', 'Férias (Funcionário)')
    _tela(m, ctx, '04-ficha-ferias.png', 'Ficha do colaborador, aba Férias (RH)')

    _secao(m, '7.12. Cadastros e Log de Auditoria',
           'manter os cadastros de apoio e permitir a rastreabilidade das ações realizadas no sistema.',
           'RH.',
           [
               '**Cadastros:** cargos (com a carga horária), setores, gestores, benefícios, usuários do sistema, dados da empresa e regra do dia de pagamento.',
               '**Log de auditoria:** consulta do histórico de ações (quem, quando, de onde e o quê), com filtros, detalhe do que mudou e exportação em CSV.',
           ],
           'caso de teste CT12, que confere o registro de acessos negados no log.')
    _tela(m, ctx, '11-rh-cadastros.png', 'Cadastros (RH)')
    _tela(m, ctx, '12-rh-auditoria.png', 'Log de auditoria (RH)')

    _secao(m, '7.13. Meus Documentos',
           'reunir os documentos que o RH guarda na ficha da pessoa e os que ele pediu para ela enviar.',
           'todos os perfis veem os próprios documentos; o RH anexa e pede documentos pela ficha do colaborador.',
           [
               'Listar os documentos com a validade, a situação e a data, e baixar por link temporário.',
               'Enviar os documentos pedidos pelo RH.',
               'O RH adiciona documentos à ficha, pede o envio e acompanha as admissões com documentos pendentes.',
           ])
    _tela(m, ctx, '39-func-documentos.png', 'Meus documentos (Funcionário, sem documentos na ficha)')
    _tela(m, ctx, '04-ficha-documentos.png', 'Ficha do colaborador, aba Documentos (RH)')
