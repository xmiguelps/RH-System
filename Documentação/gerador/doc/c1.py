# Capitulos 1 a 3: introducao, requisitos e prototipacao
from lib import *

# (id, nome, descricao original, situacao, observacao)
RF = [
    ('RF01', 'Login', 'O sistema deve permitir o acesso com e-mail e senha, gerando um token JWT para as próximas requisições.', 'Atendido',
     'Entrada com e-mail e senha; a API devolve um token de acesso JWT (15 minutos) e um token de renovação (7 dias). Limite de 5 tentativas de login por minuto por IP. Casos CT01 e CT02.'),
    ('RF02', 'Recuperação de senha', 'O sistema deve permitir que o usuário redefina a senha a partir de um código enviado ao e-mail cadastrado, válido por 15 minutos.', 'Atendido com mudança',
     'A redefinição é feita por um link enviado por e-mail (“Esqueci minha senha”), não por um código de 15 minutos. O mesmo mecanismo de link serve ao convite de primeiro acesso.'),
    ('RF03', 'Controle de acesso por perfil', 'O sistema deve liberar telas e dados de acordo com o nível de acesso do usuário (Colaborador, Gestor, RH ou Admin).', 'Parcial',
     'Existem três perfis: Funcionário, Gestor e RH (o RH tem acesso global). O perfil Admin não foi implementado. As rotas são protegidas por perfil na API e no front-end. Caso CT12.'),
    ('RF04', 'Gestão de colaboradores', 'O sistema deve permitir o cadastro, edição, visualização e inativação de funcionários (CRUD), com dados pessoais, documentos (CPF e RG) e endereço.', 'Atendido',
     'Cadastro, edição, ficha, desligamento (com agendamento) e readmissão, com CPF, RG, endereço e documentos anexos; inclui importação por planilha. Casos CT03 e CT04.'),
    ('RF05', 'Código do colaborador', 'Cada funcionário deve receber um código único e sequencial no formato FUNC-0001, e a busca na tela de funcionários deve ser feita por esse código, e não pelo nome.', 'Parcial',
     'Cada colaborador recebe uma matrícula única e sequencial gerada pelo banco (por exemplo, 00015), e não no formato FUNC-0001. A busca aceita nome, CPF ou matrícula.'),
    ('RF06', 'Cargos, setores e gestores', 'O sistema deve permitir a criação de cargos com carga horária, de setores e a alocação de gestores e funcionários nesses setores.', 'Atendido',
     'Cadastro de cargos (com carga semanal), de setores (com gestor) e de gestores, com marcação de ausência do gestor.'),
    ('RF07', 'Registro de ponto', 'O aplicativo deve permitir que o funcionário registre a entrada, a saída e o retorno do intervalo e a saída final, capturando o horário do servidor.', 'Atendido',
     'Um botão registra a próxima batida do dia com a hora do servidor. Caso CT05.'),
    ('RF08', 'Ponto offline', 'Sem internet, a batida deve ficar salva no aparelho e ser enviada ao servidor assim que a conexão voltar.', 'Não implementado',
     'O registro exige conexão com a API. Não há aplicativo nem armazenamento local (SQLite).'),
    ('RF09', 'Espelho de ponto', 'O colaborador deve visualizar o próprio espelho de ponto, o gestor o da sua equipe e o RH o de todos os funcionários.', 'Atendido',
     'Espelho mensal por perfil, com exportação em PDF e exportação do ponto do mês (CSV) para a folha de pagamento.'),
    ('RF10', 'Ajuste de ponto', 'O colaborador deve poder solicitar a correção de uma batida com justificativa, e o gestor deve aprovar ou recusar a solicitação.', 'Atendido',
     'Pedido com justificativa; a análise tem duas etapas (gestor e, depois, RH; sem gestor no setor o pedido vai direto ao RH). Caso CT06.'),
    ('RF11', 'Cálculo de horas', 'O sistema deve calcular automaticamente as horas trabalhadas e as horas extras com base na carga horária do cargo, lançando créditos e débitos no banco de horas.', 'Atendido',
     'As horas do dia são calculadas pela carga do cargo e consolidadas diariamente no banco de horas, com saldo e extrato.'),
    ('RF12', 'Holerite', 'O RH deve publicar o holerite mensal de cada funcionário em arquivo, e o colaborador deve poder consultar e baixar os seus.', 'Atendido',
     'O RH publica (ou agenda) o PDF de cada pessoa, individualmente ou em lote, e pode corrigir com uma nova versão; o colaborador consulta e baixa o seu. Caso CT10.'),
    ('RF13', 'Advertências', 'O RH e o gestor devem registrar advertências com tipo, motivo e descrição, e o sistema deve mostrar o histórico de cada colaborador em forma de semáforo.', 'Parcial',
     'Registro por RH e por gestor (da própria equipe), ciência e contestação pelo colaborador, resposta do RH e histórico por pessoa. O semáforo não foi implementado.'),
    ('RF14', 'Régua de consequências', 'O sistema deve aplicar automaticamente a régua definida pelo RH (ex.: 3 advertências leves geram 1 suspensão).', 'Não implementado',
     'Não há aplicação automática de consequências; o RH decide caso a caso.'),
    ('RF15', 'Avisos', 'O RH deve publicar avisos com data de expiração, e o sistema deve registrar quais colaboradores já visualizaram cada aviso.', 'Atendido',
     'Rascunho, publicação imediata ou agendada, expiração, destaque, registro de quem viu e lembrete por e-mail a quem não viu. Caso CT11.'),
    ('RF16', 'Treinamentos', 'O RH deve cadastrar treinamentos, indicando os obrigatórios, e acompanhar o status, a conclusão e a nota de cada colaborador.', 'Parcial',
     'Treinamentos obrigatórios e opcionais, com módulos (vídeo, texto, link ou PDF), inscrição e andamento por pessoa. Não há nota nem prova: a conclusão é por módulos concluídos. Caso CT07.'),
    ('RF17', 'Certificados', 'Ao concluir um treinamento, o sistema deve emitir um certificado com código de validação.', 'Atendido',
     'Ao concluir o último módulo, o banco cria o certificado com um código de validação; o colaborador baixa o PDF e qualquer pessoa confere o código por um link público.'),
    ('RF18', 'Formulários e testes', 'O RH deve criar formulários com perguntas ordenadas e obrigatórias (ex.: simulado de incêndio, código de conduta, teste DISC), e o colaborador deve respondê-los pelo app.', 'Atendido',
     'Assistente de criação (detalhes, perguntas, verificação e publicação), perguntas ordenadas e obrigatórias, formulário anônimo, resultado por pergunta e exportação CSV; o colaborador responde pelo site. Caso CT08.'),
    ('RF19', 'Termômetro de clima', 'O colaborador deve poder registrar diariamente como está se sentindo, por meio de um formulário do tipo clima.', 'Parcial',
     'A pesquisa de clima existe como formulário (inclusive anônimo), mas o registro diário de como a pessoa está se sentindo não foi implementado.'),
    ('RF20', 'Benefícios', 'O sistema deve exibir a vitrine de benefícios da empresa e indicar quais o colaborador possui.', 'Atendido',
     'Catálogo, vitrine (o que a pessoa tem e o que pode pedir), pedido de adesão com dependentes e trajeto do vale-transporte, e aprovação pelo RH. Caso CT09.'),
    ('RF21', 'Dashboard por perfil', 'O painel inicial deve mudar conforme o perfil. O colaborador vê tempo de casa, saldo do banco de horas, semáforo de advertências e faltas do ano; gestor e RH veem também os indicadores de absenteísmo e horas extras da equipe.', 'Parcial',
     'Há um painel para cada perfil: colaborador (ponto de hoje, banco de horas, férias, pagamento, benefícios e avisos), gestor (situação da equipe hoje e pedidos esperando) e RH (pendências, presença agora, treinamentos e últimas alterações). Não há semáforo de advertências nem indicadores de absenteísmo e horas extras.'),
    ('RF22', 'Privacidade de dados (LGPD)', 'O sistema deve exibir os dados pessoais completos (CPF, RG, endereço e atestados) apenas para os perfis autorizados, mascarando-os para os demais, e registrar quem consultou ou alterou esses dados, conforme a Lei 13.709/2018.', 'Atendido',
     'O gestor vê a ficha da equipe sem CPF e com telefone mascarado; o RH vê a ficha completa; o colaborador vê só os próprios dados. O log de auditoria registra quem entrou, criou, baixou, alterou ou teve o acesso negado, com data, perfil e IP. Caso CT12.'),
]

RF_EXTRAS = [
    ('RF23', 'Férias', 'Saldo e períodos aquisitivos, pedido com conferência das regras, análise em duas etapas (gestor e RH), sugestão de outras datas pelo gestor e calendário de férias da equipe.'),
    ('RF24', 'Atestados', 'Envio do atestado com arquivo e período coberto, validação ou recusa pelo RH; o dia validado passa a contar como falta compensada.'),
    ('RF25', 'Feriados e pagamento', 'Feriados municipais, regra do dia de pagamento, exceções por mês e exibição do próximo pagamento ao colaborador.'),
    ('RF26', 'Documentos do colaborador', 'O RH anexa documentos à ficha ou pede que a pessoa os envie; o colaborador consulta e envia os seus. O download é feito por link temporário.'),
    ('RF27', 'Importação por planilha', 'Planilha modelo, prévia com os erros por linha e coluna e confirmação “tudo ou nada” para cadastrar vários colaboradores de uma vez.'),
    ('RF28', 'Log de auditoria', 'Consulta do histórico de ações (quem, quando, de onde e o quê), com o detalhe do que mudou e exportação em CSV, para o RH.'),
    ('RF29', 'Convites e e-mails', 'Convite de primeiro acesso, lembretes e redefinição de senha enviados por e-mail por uma fila, com novas tentativas em caso de falha.'),
    ('RF30', 'Tarefas em segundo plano', 'Publicações e desligamentos agendados, consolidação diária do banco de horas e limpeza de dados antigos, executados por um agendador.'),
    ('RF31', 'Configuração da empresa', 'Nome, estado, município, horário padrão de trabalho e dia de pagamento da empresa.'),
    ('RF32', 'Candidatura pública', 'Formulário aberto por link, sem login, com verificação anti-robô (Cloudflare Turnstile) e envio de currículo, para processos de seleção.'),
]

RN = [
    ('RN01', 'Limite de horas extras', 'O sistema deve emitir um alerta ao gestor caso um colaborador exceda 2 horas extras em um único dia.', 'Não implementado',
     'Não há alerta de horas extras.'),
    ('RN02', 'Validação de ponto', 'Registros de ponto não podem ser inseridos com datas ou horários retroativos pelo próprio funcionário. Apenas o gestor, com justificativa, pode ajustar o espelho de ponto.', 'Atendido',
     'A batida usa sempre a hora do servidor; o funcionário não informa data nem hora. Correções só por pedido de ajuste com justificativa, aprovado pelo gestor e pelo RH. Casos CT05 e CT06.'),
    ('RN03', 'Acesso por perfil', 'Funcionários só podem ver os próprios dados e espelho de ponto. Gestores visualizam os dados do seu setor. RH e Admin têm acesso global.', 'Atendido',
     'O funcionário vê só o que é seu, o gestor vê o setor e o RH vê tudo. Como não há perfil Admin, o acesso global é do RH. Caso CT12.'),
    ('RN04', 'Sequência das batidas', 'A ordem é entrada, saída para o intervalo, retorno e saída. Uma nova entrada só é liberada depois da saída.', 'Atendido',
     'O servidor aceita só a próxima batida esperada; uma batida fora da ordem é recusada com o código 409. Caso CT05.'),
    ('RN05', 'Batida offline', 'A batida feita sem internet mantém o horário do aparelho e fica marcada para conferência do gestor na sincronização.', 'Não implementado',
     'Consequência de o ponto offline (RF08) não ter sido implementado.'),
    ('RN06', 'Semáforo de advertências', 'Verde sem advertências ativas, amarelo com 1 ou 2 e vermelho com 3 ou mais.', 'Não implementado',
     'O sistema lista as advertências da pessoa, mas não calcula nem mostra o semáforo.'),
    ('RN07', 'Régua de consequências', '3 advertências leves geram 1 suspensão e 2 suspensões levam à análise de justa causa, sempre com aprovação do RH.', 'Não implementado',
     'Ver RF14.'),
    ('RN08', 'Alerta de clima', '3 dias seguidos com a resposta “Estressado” no termômetro de clima geram um alerta confidencial para o RH.', 'Não implementado',
     'Depende do termômetro diário (RF19), não implementado.'),
    ('RN09', 'Proteção de dados (LGPD)', 'CPF e RG aparecem mascarados para quem não tem perfil Admin.', 'Atendido com mudança',
     'Sem o perfil Admin, o RH vê os dados completos; o gestor vê a ficha da equipe sem CPF e com telefone mascarado.'),
    ('RN10', 'Código do colaborador', 'O código FUNC é gerado em sequência, é único e não pode ser alterado depois do cadastro.', 'Parcial',
     'A matrícula é gerada em sequência pelo banco (tabela SEQUENCIAS) e é única; o formato é numérico (00015), não FUNC-0001.'),
]

RNF = [
    ('RNF01', 'Desempenho', 'O registro de ponto deve ser concluído e sincronizado com o servidor em menos de 2 segundos.', 'Atendido',
     'Medido no ambiente local (API e banco na mesma máquina): a batida respondeu em 23 ms. No ambiente do Azure, a partir de um computador em Santos e com o servidor na Espanha, a batida respondeu em 675 ms em uma medição (seção 8.5). Não foi medido sob carga.'),
    ('RNF02', 'Disponibilidade', 'A API deve ter uma arquitetura preparada para alta disponibilidade (meta de 99,9% de uptime).', 'Não avaliado',
     'A meta de 99,9% não foi medida. O sistema foi publicado no Azure em 07/12/2026, mas como demonstração, com uma única instância e banco sem alta disponibilidade. A API expõe a verificação de saúde GET /health, que respondeu 200 no ambiente publicado.'),
    ('RNF03', 'Segurança', 'A comunicação entre o app Flutter e a API C# deve ocorrer apenas por HTTPS, com autenticação via token JWT.', 'Atendido com mudança',
     'No ambiente do Azure (07/12/2026) o site e a API só respondem por HTTPS (o HTTP é redirecionado), com autenticação por token JWT, CORS restrito, política de segurança de conteúdo (CSP), limite de tentativas de login e verificação anti-robô na candidatura pública. O cliente é o site em React, e não um app Flutter. No ambiente local de desenvolvimento a comunicação é HTTP.'),
    ('RNF04', 'Senhas', 'As senhas devem ser guardadas com hash BCrypt, nunca em texto puro.', 'Atendido com mudança',
     'As senhas são guardadas com hash PBKDF2 (o PasswordHasher do ASP.NET Core), em vez de BCrypt; nunca em texto puro.'),
    ('RNF05', 'Multiplataforma', 'O front-end deve ser desenvolvido em Dart e Flutter, com um único código para Android, iOS e Web.', 'Não implementado',
     'O front-end é um site em React e TypeScript, usado no navegador. Flutter não foi usado e não há aplicativo para Android ou iOS.'),
    ('RNF06', 'Back-end', 'A API deve ser desenvolvida em C# com ASP.NET Core, organizada em camadas (Clean Architecture) e usando Entity Framework Core para acessar o banco.', 'Atendido',
     'C# com ASP.NET Core (.NET 10), em quatro projetos (Api, Application, Domain e Infrastructure) e Entity Framework Core 9.'),
    ('RNF07', 'Banco de dados', 'O banco principal deve ser MySQL 8, com tabelas InnoDB e integridade garantida por chaves estrangeiras. No aparelho, o app usa SQLite apenas para guardar as batidas feitas sem internet.', 'Atendido',
     'MySQL 8.4, todas as tabelas InnoDB e 72 chaves estrangeiras. O SQLite não existe porque não há ponto offline (RF08).'),
    ('RNF08', 'Usabilidade', 'Bater o ponto deve exigir um único toque. O menu lateral usa apenas ícones e mostra uma aba por vez, com o mesmo layout no celular e no computador.', 'Parcial',
     'Bater o ponto exige um único clique no botão da próxima batida. O menu lateral é de texto, agrupado por área e por perfil (não é só de ícones). A interface foi feita e testada para o navegador do computador.'),
    ('RNF09', 'Manutenibilidade', 'O front-end deve seguir o padrão MVVM com Riverpod, e o código deve ser versionado no GitHub com commits organizados por entrega.', 'Parcial',
     'O front-end usa React com TanStack Query, organizado por funcionalidade (não MVVM com Riverpod). O código está no GitHub, em 37 pull requests, um por entrega.'),
    ('RNF10', 'Testes', 'As regras de negócio devem ser cobertas por testes unitários em xUnit, e os fluxos principais do app por testes de integração no Flutter.', 'Atendido com mudança',
     'xUnit no back-end (4.463 testes: 151 de domínio, 1.299 de aplicação e 3.013 de integração com MySQL real) e Vitest no front-end (1.270 testes). Não há testes em Flutter.'),
]


def contagem(lista, indice=3):
    c = {}
    for x in lista:
        c[x[indice]] = c.get(x[indice], 0) + 1
    return c


def resumo_situacao(lista):
    c = contagem(lista)
    ordem = ['Atendido', 'Atendido com mudança', 'Parcial', 'Não implementado', 'Não avaliado']
    partes = [f'{c[k]} {k.lower()}' for k in ordem if k in c]
    return ', '.join(partes)


def construir(m, ctx):
    # ------------------------------------------------------------ 1
    m.h1('1. INTRODUÇÃO')
    m.p('A Aplicação Automatizada de Recursos Humanos, chamada neste documento de **RH System**, centraliza e organiza os processos relacionados à gestão de funcionários, ao controle de jornada, à administração de treinamentos, à disponibilização de documentos e à comunicação interna da organização.')
    m.p('O sistema foi construído em módulos integrados: um site (front-end) que consome uma API (back-end) e guarda todas as informações em um banco de dados relacional MySQL. A proposta reduz a dependência de controles manuais, facilita o acesso aos dados e traz mais organização, segurança e eficiência aos processos administrativos.')
    m.p('Este documento registra o que foi planejado, o que foi efetivamente construído e como foi verificado. Onde o resultado difere do plano original, a diferença está declarada de forma explícita, principalmente nas tabelas de requisitos (capítulo 2), no quadro de divergências (capítulo 6) e nos resultados dos testes (capítulo 8).')

    m.h2('1.1. Contextualização')
    m.p('A gestão de Recursos Humanos envolve diferentes atividades, como o cadastro de funcionários, o controle de ponto, o gerenciamento de benefícios, o acompanhamento de treinamentos e a divulgação de comunicados internos.')
    m.p('Quando essas atividades são realizadas por meio de controles descentralizados, podem ocorrer dificuldades para localizar informações, manter registros atualizados e acompanhar solicitações administrativas.')
    m.p('Nesse contexto, a aplicação propõe reunir essas funcionalidades em um único sistema, permitindo que funcionários, gestores e equipe de RH utilizem os recursos disponíveis conforme seus respectivos níveis de acesso.')

    m.h2('1.2. Problema identificado')
    m.p('A necessidade identificada consiste em organizar e centralizar as informações e os processos de Recursos Humanos, evitando a dispersão de registros e facilitando o acompanhamento das atividades administrativas.')
    m.p('Em muitas empresas o controle de jornada ainda depende de sistemas antigos ou de planilhas: o RH perde dias no fechamento do mês juntando as batidas manualmente e o gestor não sabe, em tempo real, quem está atrasado ou fazendo hora extra. A ausência de uma estrutura integrada também dificulta a consulta de dados funcionais, o controle de treinamentos, a disponibilização de holerites e a comunicação de avisos internos.')
    m.p('Dessa forma, o projeto busca desenvolver uma aplicação capaz de estruturar esses processos em um ambiente centralizado, com dados relacionados e acessíveis de acordo com as permissões estabelecidas.')

    m.h2('1.3. Objetivos do projeto')
    m.p('O objetivo geral é desenvolver uma aplicação automatizada de Recursos Humanos que centralize informações e processos relacionados à administração de funcionários e à organização interna da empresa.')
    m.p('Como objetivos específicos, destacam-se:', manter=True)
    m.lista([
        'Implementar o cadastro e o gerenciamento de funcionários.',
        'Organizar cargos, setores, gestores e níveis de acesso.',
        'Disponibilizar funcionalidades para controle de ponto, banco de horas e manutenção de registros de jornada.',
        'Gerenciar treinamentos, participações e certificados.',
        'Permitir a criação de formulários, perguntas e registros de respostas.',
        'Organizar os benefícios associados aos funcionários.',
        'Disponibilizar registros de holerites e documentos.',
        'Centralizar avisos internos e seus registros de visualização.',
        'Permitir o gerenciamento de advertências.',
        'Estruturar um banco de dados relacional que preserve a integridade das informações.',
    ])
    m.p('O capítulo 10 retoma cada um desses objetivos e informa em que medida foi alcançado.')

    m.h2('1.4. Justificativa')
    m.p('O desenvolvimento da aplicação justifica-se pela necessidade de melhorar a organização dos processos administrativos relacionados à gestão de pessoas. A centralização das informações permite reduzir a fragmentação dos registros, facilitar consultas e tornar os procedimentos mais consistentes.')
    m.p('A utilização de um banco de dados relacional possibilita estabelecer vínculos entre funcionários, cargos, setores, treinamentos, benefícios e demais informações do sistema. Além disso, a definição de níveis de acesso contribui para a proteção dos dados e para a utilização adequada das funcionalidades.')
    m.p('A elaboração prévia dos requisitos, dos modelos de dados e dos protótipos também permitiu validar a estrutura da solução antes do desenvolvimento completo, reduzindo inconsistências e retrabalho.')

    m.h2('1.5. Escopo entregue e estado atual do projeto')
    m.p('O que foi entregue é um sistema web completo para os três perfis de uso (funcionário, gestor e RH), com API, banco de dados e testes automatizados. A Tabela 1 resume o projeto em números, medidos em 02/12/2026.')
    m.tabela(['Item', 'Situação em 02/12/2026'], [
        ['Back-end', 'API REST em C# com ASP.NET Core (.NET 10), com 226 operações descritas em um contrato OpenAPI'],
        ['Front-end', 'Site em React e TypeScript, com telas para funcionário, gestor e RH'],
        ['Banco de dados', 'MySQL 8.4 com 48 tabelas, 72 chaves estrangeiras, 165 restrições CHECK, 36 gatilhos, 8 funções e 28 procedures'],
        ['Testes automatizados', '4.463 no back-end (151 de domínio, 1.299 de aplicação e 3.013 de integração) e 1.270 no front-end; todos passando'],
        ['Casos de teste do capítulo 8', '13 de 13 executados no sistema real e aprovados (um deles só depois de corrigido um defeito encontrado na execução)'],
        ['Implantação', 'Ambiente de demonstração no Microsoft Azure (Espanha Central), publicado e verificado em 07/12/2026: API, site, banco MySQL, armazenamento de arquivos e envio de e-mails'],
        ['Código-fonte', 'Repositório no GitHub, com 37 pull requests integrados à ramificação principal antes desta versão do documento'],
    ], [4.2, 11.7], titulo='O projeto em números', tamanho=10)
    m.p('**O que foi implantado e o que não foi feito.** Em 07/12/2026 o sistema foi publicado em um ambiente de demonstração no Microsoft Azure (capítulo 5) e verificado lá (seção 8.5). Esse ambiente não é de produção: tem uma única instância, o banco não tem alta disponibilidade e a senha das contas de demonstração é pública. Os 13 casos de teste do capítulo 8 foram executados em ambiente local, com Docker. Também não foram desenvolvidos o aplicativo móvel, o ponto offline, o perfil Admin, o semáforo e a régua de advertências, o termômetro diário de clima e o alerta de horas extras. A situação de cada requisito original está na coluna “Situação” das tabelas do capítulo 2.')

    # ------------------------------------------------------------ 2
    m.h1('2. LEVANTAMENTO DE REQUISITOS')
    m.p('O levantamento de requisitos tem como finalidade identificar as funcionalidades e as condições necessárias para o funcionamento da aplicação. Os requisitos foram organizados em funcionais, regras de negócio e não funcionais, considerando os módulos do modelo de dados do projeto.')
    m.p('Os requisitos e as regras abaixo são os da Entrega Parcial 1 (14/10/2026), com a redação original. Para cada um, a coluna **Situação** informa o que existe no sistema em 02/12/2026, com uma observação do que foi feito ou do que mudou. Os rótulos são: **Atendido**; **Atendido com mudança** (a necessidade é atendida de outra forma que a descrita); **Parcial** (parte do requisito existe); **Não implementado**; e **Não avaliado** (não foi possível verificar). Quando um caso de teste do capítulo 8 comprova o requisito, ele é citado.')

    m.h2('2.1. Requisitos Funcionais')
    m.p('Os requisitos funcionais descrevem as operações que o sistema oferece aos seus usuários. Dos 22 requisitos originais, ' + resumo_situacao(RF) + '.')
    linhas = [[a, b, c, d + '\n' + e] for (a, b, c, d, e) in RF]
    m.tabela(['ID', 'Requisito', 'Descrição', 'Situação e observações'], linhas, [1.5, 2.7, 5.3, 6.4], tamanho=9, coluna_id=True, coluna_situacao=3, titulo='Requisitos funcionais do levantamento original')
    m.p('Durante o desenvolvimento, a análise dos protótipos e do contrato da API fez surgir funcionalidades que não constavam do levantamento original. Elas foram implementadas e estão relacionadas na Tabela 3.', manter=True)
    m.tabela(['ID', 'Funcionalidade', 'Descrição'], [[a, b, c] for a, b, c in RF_EXTRAS], [1.5, 3.5, 10.9], tamanho=9, coluna_id=True, titulo='Funcionalidades implementadas além do levantamento original')

    m.h2('2.2. Regras de Negócio')
    m.p('Regras que limitam ou orientam o comportamento do sistema de acordo com as políticas da empresa. Das 10 regras originais, ' + resumo_situacao(RN) + '.')
    m.tabela(['ID', 'Regra', 'Descrição', 'Situação e observações'], [[a, b, c, d + '\n' + e] for (a, b, c, d, e) in RN], [1.5, 2.7, 5.3, 6.4], tamanho=9, coluna_id=True, coluna_situacao=3, titulo='Regras de negócio do levantamento original')

    m.h2('2.3. Requisitos Não Funcionais')
    m.p('Os requisitos não funcionais estabelecem critérios de segurança, qualidade e funcionamento da aplicação. Dos 10 requisitos originais, ' + resumo_situacao(RNF) + '.')
    m.tabela(['ID', 'Requisito', 'Descrição', 'Situação e observações'], [[a, b, c, d + '\n' + e] for (a, b, c, d, e) in RNF], [1.5, 2.7, 5.3, 6.4], tamanho=9, coluna_id=True, coluna_situacao=3, titulo='Requisitos não funcionais do levantamento original')

    # ------------------------------------------------------------ 3
    m.h1('3. PROTOTIPAÇÃO')
    m.p('A prototipação consiste na representação visual das principais telas da aplicação antes do desenvolvimento completo. O objetivo é validar a disposição dos elementos, a navegação, os formulários e a organização das funcionalidades, garantindo coerência entre a interface e os requisitos identificados.')

    m.h2('3.1. Protótipos das telas na ferramenta Figma')
    m.p('Os protótipos foram elaborados no Figma e exportados como imagens, guardadas na pasta Figma/telas do repositório. São 61 telas, que cobrem os três perfis: 32 do RH, 14 do funcionário e 15 do gestor. A tela de login não consta entre as telas exportadas do Figma; ela segue o mesmo padrão visual.')
    m.p('As telas previstas, e o que cada uma entrega, são:', manter=True)
    m.lista([
        '**Login:** autenticação por e-mail e senha.',
        '**Painel principal:** apresentação dos módulos e dos acessos disponíveis ao usuário.',
        '**Cadastro de funcionários:** inclusão, consulta e atualização dos dados funcionais.',
        '**Controle de ponto:** visualização dos registros de jornada e acesso às solicitações de manutenção.',
        '**Treinamentos:** consulta de treinamentos, acompanhamento de participações e acesso aos certificados.',
        '**Formulários:** criação de formulários, gerenciamento de perguntas e preenchimento de respostas.',
        '**Benefícios:** consulta e gerenciamento dos benefícios associados aos funcionários.',
        '**Holerites:** listagem dos documentos por mês e ano.',
        '**Avisos internos:** consulta de comunicados e acompanhamento das visualizações.',
        '**Gestão administrativa:** gerenciamento de cargos, setores, gestores, usuários e níveis de acesso.',
    ])
    m.p('Os protótipos adotam uma identidade visual consistente (menu lateral escuro, fundo claro, cartões e tabelas), navegação organizada, formulários claros e mensagens de validação, confirmação e erro. A interface considera os níveis de acesso: cada perfil enxerga um menu diferente. A Figura 1 mostra um exemplo, a tela “Meu ponto” do funcionário; a tela implementada correspondente está no capítulo 7.')
    m.figura(ctx['figma_meu_ponto'], 8.4, 'Protótipo da tela “Meu ponto” do funcionário, no Figma', 'Fonte: arquivo de protótipos do projeto (Figma).', altura_max_cm=12.5)

    m.h2('3.2. Fluxo de navegação')
    m.p('O fluxo de navegação representa o caminho percorrido pelo usuário durante a utilização da aplicação. O fluxo geral é:', manter=True)
    m.numerada([
        'O usuário acessa a aplicação.',
        'O sistema apresenta a tela de login.',
        'O usuário informa suas credenciais.',
        'O sistema valida as credenciais e verifica as permissões correspondentes.',
        'O usuário é levado à sua tela inicial (o funcionário e o RH têm painéis diferentes).',
        'O usuário seleciona um módulo disponível no menu lateral.',
        'O sistema apresenta a tela correspondente à funcionalidade selecionada.',
        'O usuário realiza uma consulta, cadastro ou atualização autorizada.',
        'O sistema valida os dados informados e processa a operação.',
        'O sistema apresenta uma mensagem com o resultado da operação.',
        'O usuário pode retornar ao painel, acessar outro módulo ou encerrar a sessão.',
    ])
    m.p('O fluxo se adapta às particularidades de cada módulo. A manutenção de ponto, por exemplo, inclui uma etapa de análise pelo gestor e outra pelo RH, e o acesso aos holerites respeita as permissões de visualização: cada pessoa só baixa os próprios. No primeiro acesso, o colaborador recebe um convite por e-mail e define a própria senha; quem esquece a senha usa a opção “Esqueci minha senha”, na tela de login.')
