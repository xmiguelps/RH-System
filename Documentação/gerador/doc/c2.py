# Capitulos 4 e 5: modelagem do banco de dados e arquitetura
import re
from lib import *

FINALIDADES = {
    # tabelas do modelo inicial (texto original do documento)
    'FUNCIONARIOS': 'Armazenar os dados pessoais e funcionais dos colaboradores.',
    'FUNCIONARIOS_DETALHES': 'Armazenar informações cadastrais complementares dos funcionários (CPF, RG, endereço e contato).',
    'CARGOS': 'Manter o cadastro de cargos e suas descrições.',
    'SETORES': 'Registrar os setores da organização e suas informações.',
    'GESTORES': 'Associar gestores aos respectivos vínculos funcionais.',
    'NIVEIS_DE_ACESSO': 'Definir os níveis de acesso disponíveis no sistema (Funcionário, Gestor e RH).',
    'USUARIOS': 'Armazenar as contas de acesso vinculadas aos funcionários.',
    'PONTOS': 'Registrar o dia de ponto de cada funcionário e os dados da jornada.',
    'BANCOS_HORAS': 'Registrar lançamentos e informações referentes ao banco de horas.',
    'PONTOS_MANUTENCOES': 'Armazenar solicitações de manutenção ou correção de ponto.',
    'FERIAS': 'Registrar períodos de férias e informações relacionadas à sua solicitação e análise.',
    'FERIADOS': 'Manter o cadastro de feriados e suas características.',
    'TREINAMENTOS': 'Armazenar o catálogo de treinamentos disponíveis.',
    'TREINAMENTOS_FUNCIONARIOS': 'Registrar os vínculos e a participação dos funcionários em treinamentos.',
    'TREINAMENTOS_CERTIFICADOS': 'Armazenar os dados dos certificados relacionados aos treinamentos e funcionários.',
    'BENEFICIOS': 'Manter o catálogo de benefícios oferecidos pela organização.',
    'BENEFICIOS_FUNCIONARIOS': 'Registrar a associação dos benefícios aos funcionários e a análise do pedido.',
    'FORMULARIOS': 'Armazenar os formulários cadastrados.',
    'FORMULARIOS_PERGUNTAS': 'Registrar as perguntas pertencentes aos formulários.',
    'FORMULARIOS_RESPOSTAS': 'Armazenar as respostas fornecidas pelos funcionários.',
    'AVISOS': 'Registrar os comunicados publicados no sistema.',
    'AVISOS_VISUALIZACOES': 'Registrar as visualizações dos avisos pelos funcionários.',
    'HOLERITES': 'Armazenar os registros dos holerites e os caminhos dos respectivos arquivos.',
    'ADVERTENCIAS': 'Registrar as advertências e suas informações associadas.',
    # tabelas acrescentadas durante o desenvolvimento
    'FUNCIONARIOS_DOCUMENTOS': 'Registrar os documentos anexados à ficha do colaborador (ou pedidos a ele) e o caminho do arquivo.',
    'DEPENDENTES': 'Registrar os dependentes incluídos nos benefícios.',
    'DESLIGAMENTOS_AGENDADOS': 'Guardar os desligamentos marcados para uma data futura.',
    'USUARIOS_TOKENS_SENHA': 'Controlar os links de convite e de redefinição de senha (só o hash do token) e sua validade.',
    'REFRESH_TOKENS': 'Controlar as sessões renovadas (só o hash do token de renovação) e sua revogação.',
    'PONTOS_MARCACOES': 'Registrar cada batida do dia (entrada, saída, retorno), com o tipo, a hora do servidor e a origem.',
    'PONTOS_MANUTENCOES_ITENS': 'Detalhar as batidas propostas em cada pedido de ajuste de ponto.',
    'ATESTADOS': 'Registrar os atestados enviados, o período coberto e a decisão do RH.',
    'TREINAMENTOS_MODULOS': 'Guardar os módulos (vídeo, texto, link ou PDF) de cada treinamento.',
    'TREINAMENTOS_MODULOS_PROGRESSO': 'Registrar quais módulos cada colaborador concluiu.',
    'TREINAMENTOS_PUBLICO': 'Definir o público do treinamento (todos, setores ou pessoas escolhidas).',
    'FORMULARIOS_PERGUNTAS_ALTERNATIVAS': 'Guardar as alternativas das perguntas de escolha.',
    'FORMULARIOS_PARTICIPACOES': 'Registrar quem participou de cada formulário, para saber quem ainda falta responder.',
    'FORMULARIOS_DESTINATARIOS': 'Definir quem deve responder cada formulário (pessoas, setores e avaliados).',
    'FORMULARIOS_CANDIDATOS': 'Registrar os candidatos que responderam um formulário por link público.',
    'TRAJETOS_VALE_TRANSPORTE': 'Guardar os trajetos do vale-transporte informados e sua aprovação.',
    'PAGAMENTOS_EXCECOES': 'Guardar a data de pagamento dos meses que fogem da regra do dia.',
    'AUDITORIA_EVENTOS': 'Registrar quem fez o quê, quando, de onde e por qual canal.',
    'AUDITORIA_MUDANCAS': 'Registrar o valor antes e depois de cada campo alterado.',
    'SEQUENCIAS': 'Gerar números em sequência (como a matrícula dos colaboradores).',
    'TAREFAS_AGENDADAS': 'Fila de tarefas em segundo plano (consolidação do banco de horas, desligamentos agendados, férias, lembretes de formulário e limpezas).',
    'FILA_EMAILS': 'Fila de e-mails a enviar, com tentativas e situação.',
    'IMPORTACOES': 'Registrar as importações de planilhas e seus resultados.',
    'CONFIGURACOES_EMPRESA': 'Guardar os dados e a configuração da empresa.',
}

ORIGINAIS = ['FUNCIONARIOS', 'FUNCIONARIOS_DETALHES', 'CARGOS', 'SETORES', 'GESTORES', 'NIVEIS_DE_ACESSO', 'USUARIOS', 'PONTOS', 'BANCOS_HORAS', 'PONTOS_MANUTENCOES', 'FERIAS', 'FERIADOS', 'TREINAMENTOS', 'TREINAMENTOS_FUNCIONARIOS', 'TREINAMENTOS_CERTIFICADOS', 'BENEFICIOS', 'BENEFICIOS_FUNCIONARIOS', 'FORMULARIOS', 'FORMULARIOS_PERGUNTAS', 'FORMULARIOS_RESPOSTAS', 'AVISOS', 'AVISOS_VISUALIZACOES', 'HOLERITES', 'ADVERTENCIAS']

DESCRICAO_DOS_DIAGRAMAS = {
    1: 'Reúne cargos, níveis de acesso, setores, gestores, funcionários, os detalhes cadastrais e os documentos da ficha. É o núcleo do modelo: quase todas as outras tabelas apontam para FUNCIONARIOS.',
    2: 'Contas de acesso (USUARIOS), links de convite e de redefinição de senha, sessões renovadas, dependentes e desligamentos agendados.',
    3: 'O dia de ponto (PONTOS) tem várias batidas (PONTOS_MARCACOES); os pedidos de ajuste (PONTOS_MANUTENCOES) trazem as batidas propostas em PONTOS_MANUTENCOES_ITENS; o banco de horas guarda os lançamentos diários.',
    4: 'Férias (com a etapa do gestor e a confirmação do RH), feriados e atestados (com a validação pelo RH).',
    5: 'Treinamentos, seus módulos e o progresso de cada pessoa, as inscrições e andamento (TREINAMENTOS_FUNCIONARIOS), o público e os certificados emitidos.',
    6: 'Formulários, perguntas, alternativas das perguntas de escolha, respostas e candidatos que respondem por link público.',
    7: 'Quem deve responder cada formulário (destinatários) e quem já participou (participações), inclusive nas avaliações de pessoas.',
    8: 'Catálogo de benefícios, adesões dos funcionários, trajetos do vale-transporte, exceções do dia de pagamento e os holerites.',
    9: 'Avisos e o registro de quem os viu; advertências de funcionários, com o gestor ou o RH que as registrou.',
    10: 'Tabelas de apoio: auditoria (eventos e mudanças), sequências (matrícula), tarefas agendadas, fila de e-mails, importações e configuração da empresa.',
}


def tipo_base(t):
    return re.sub(r'\(.*\)', '', t).upper()


def construir(m, ctx):
    esq = ctx['esquema']
    modulos = ctx['modulos']
    meta = ctx['meta']

    # ------------------------------------------------------------ 4
    m.h1('4. MODELAGEM DO BANCO DE DADOS')
    m.p('A modelagem do banco de dados tem como finalidade estruturar as informações da aplicação, definir as entidades necessárias e estabelecer os relacionamentos entre os registros. Essa etapa é fundamental para garantir a integridade dos dados e apoiar as funcionalidades previstas.')
    m.p('O modelo nasceu na Entrega Parcial 1 com **24 tabelas**, representadas no MER e no DER das figuras 2 e 3. Durante o desenvolvimento, as necessidades reais das telas e das regras (várias batidas por dia, férias em duas etapas, módulos de treinamento, auditoria, filas de e-mail, entre outras) levaram o banco a **48 tabelas**. Este capítulo apresenta o modelo inicial e, em seguida, o modelo final, gerado a partir do esquema real do banco; os dois são o mesmo banco, em momentos diferentes.')

    m.h2('4.1. MER — Modelo Entidade-Relacionamento')
    m.p('O Modelo Entidade-Relacionamento (MER) representa conceitualmente os dados do sistema, identificando as entidades, seus atributos e os relacionamentos necessários para o funcionamento da aplicação. A Figura 2 apresenta o MER do modelo inicial.')
    m.p('As principais entidades do modelo inicial são:', manter=True)
    m.lista([
        '**Estrutura organizacional:** FUNCIONARIOS, FUNCIONARIOS_DETALHES, CARGOS, SETORES, GESTORES e NIVEIS_DE_ACESSO.',
        '**Autenticação e acesso:** USUARIOS.',
        '**Controle de jornada:** PONTOS, BANCOS_HORAS e PONTOS_MANUTENCOES.',
        '**Gestão de ausências e calendário:** FERIAS e FERIADOS.',
        '**Capacitação profissional:** TREINAMENTOS, TREINAMENTOS_FUNCIONARIOS e TREINAMENTOS_CERTIFICADOS.',
        '**Benefícios:** BENEFICIOS e BENEFICIOS_FUNCIONARIOS.',
        '**Formulários:** FORMULARIOS, FORMULARIOS_PERGUNTAS e FORMULARIOS_RESPOSTAS.',
        '**Comunicação interna:** AVISOS e AVISOS_VISUALIZACOES.',
        '**Documentos e registros administrativos:** HOLERITES e ADVERTENCIAS.',
    ], alinhamento='left')
    m.p('O modelo apresenta FUNCIONARIOS como uma entidade central, responsável por estabelecer vínculos com diferentes informações administrativas e operacionais. Por meio de identificadores e chaves estrangeiras, os funcionários são associados a cargos, setores, gestores, níveis de acesso, registros de jornada, treinamentos, benefícios, férias, holerites e advertências, entre outras informações.')
    m.p('A entidade FUNCIONARIOS_DETALHES complementa o cadastro principal, armazenando informações adicionais, como CPF, RG, endereço, telefone e dados de contato. A separação entre as duas entidades permite organizar os dados cadastrais e funcionais em estruturas distintas.')
    m.p('As entidades associativas, como TREINAMENTOS_FUNCIONARIOS e BENEFICIOS_FUNCIONARIOS, permitem registrar vínculos entre funcionários e outros cadastros, mantendo informações específicas de cada associação. De forma semelhante, AVISOS_VISUALIZACOES relaciona os comunicados aos funcionários que os visualizaram. Nos formulários, FORMULARIOS representa o cadastro principal, FORMULARIOS_PERGUNTAS armazena as perguntas e FORMULARIOS_RESPOSTAS registra as respostas associadas aos formulários, às perguntas e aos funcionários.')
    novas = [n for n in esq if n not in ORIGINAIS]
    m.p(f'**Entidades acrescentadas na evolução do modelo.** As {len(novas)} tabelas novas atendem a necessidades que apareceram nas telas e nas regras: dependentes, documentos da ficha e desligamentos agendados; links de senha e sessões renovadas; as batidas do dia e os itens dos pedidos de ajuste; atestados; módulos e progresso dos treinamentos e seu público; alternativas, destinatários, participações e candidatos dos formulários; trajetos do vale-transporte e exceções de pagamento; auditoria; sequências; tarefas agendadas, fila de e-mails, importações e configuração da empresa.')
    m.figura(ctx['mer'], 12.2, 'MER do modelo inicial (24 entidades)', 'Fonte: elaborado pelos autores (arquivo MER_RHSystem.drawio, no repositório).', altura_max_cm=22.0)

    m.h2('4.2. DER — Diagrama Entidade-Relacionamento')
    m.p('O Diagrama Entidade-Relacionamento apresenta graficamente a estrutura do banco de dados, incluindo as tabelas, as chaves primárias, as chaves estrangeiras e os relacionamentos entre as entidades. A Figura 3 mostra o DER do modelo inicial, com os atributos de cada tabela.')
    m.figura(ctx['der'], 15.5, 'DER do modelo inicial (24 tabelas)', 'Fonte: elaborado pelos autores (MySQL Workbench).', altura_max_cm=20.0)
    m.p('O DER do modelo final é grande demais para uma única figura. Por isso é apresentado em dez diagramas, um por módulo (Figuras 4 a 13), **gerados automaticamente a partir do esquema real do banco** (a mesma fonte dos scripts SQL), de modo que não divergem da implementação. Cada diagrama mostra as chaves primárias (PK) e estrangeiras (FK) das tabelas do módulo; tabelas de outros módulos aparecem apenas como referência, só com a chave. Os demais atributos estão no dicionário de dados (Apêndice A).')
    for item in meta:
        n = item['n']
        m.p(f'**{item["titulo"]}.** {DESCRICAO_DOS_DIAGRAMAS[n]}', manter=True)
        m.figura(ctx['figs'][n], 15.0, f'DER do módulo “{item["titulo"]}” (modelo final)', 'Fonte: gerado a partir do esquema do banco de dados (scripts V001 a V007).', altura_max_cm=17.0)

    m.h2('4.3. Modelo Físico')
    m.p('O Modelo Físico descreve como a estrutura lógica foi implementada no sistema gerenciador de banco de dados, o MySQL 8.4. Ele define tabelas, colunas, tipos de dados, chaves e restrições necessárias para a persistência das informações. A definição completa, tabela por tabela, está no Apêndice A.')

    m.h3('4.3.1. Tabelas')
    m.p(f'O banco é criado por sete scripts SQL (V001 a V007) e tem {len(esq)} tabelas de negócio, todas InnoDB, mais uma tabela de controle dos scripts já aplicados (SCHEMA_VERSOES). A Tabela {m.n_tab + 1} lista as tabelas por módulo, com a finalidade de cada uma. A coluna “Origem” indica se a tabela já existia no modelo inicial ou foi acrescentada durante o desenvolvimento.')
    linhas = []
    for nome_mod, tabelas in modulos:
        for t in tabelas:
            linhas.append([t, FINALIDADES[t], 'Inicial' if t in ORIGINAIS else 'Acrescentada'])
    m.tabela(['Tabela', 'Finalidade', 'Origem'], linhas, [5.4, 8.5, 2.0], tamanho=9, titulo='Tabelas do banco de dados, na ordem dos módulos', centralizar=(2,))

    m.h3('4.3.2. Campos')
    total_col = sum(len(t['colunas']) for t in esq.values())
    m.p(f'Os campos correspondem às colunas responsáveis pelo armazenamento das informações em cada tabela. O banco tem **{total_col} colunas** no total; seus nomes, tipos e restrições estão no Apêndice A, gerado diretamente do esquema real do banco.')
    f = esq['FUNCIONARIOS']
    m.p('Na tabela FUNCIONARIOS, por exemplo, estão os campos ' + ', '.join(c['nome'] for c in f['colunas']) + '. Eles permitem identificar o funcionário, armazenar informações pessoais e funcionais e estabelecer vínculos com cargos, setores, gestores e níveis de acesso.', 'left')
    p_ = esq['PONTOS']
    m.p('Na tabela PONTOS estão os campos ' + ', '.join(c['nome'] for c in p_['colunas']) + '. Em relação ao modelo inicial, as horas de entrada e saída saíram dessa tabela e passaram para PONTOS_MARCACOES, que guarda cada batida do dia (entrada, saída para o intervalo, retorno e saída), a hora do servidor e a origem do registro.', 'left')
    t_ = esq['TREINAMENTOS']
    m.p('Na tabela TREINAMENTOS estão os campos ' + ', '.join(c['nome'] for c in t_['colunas']) + ', destinados à caracterização e ao controle dos treinamentos cadastrados.', 'left')
    u_ = esq['USUARIOS']
    m.p('A tabela USUARIOS tem os campos ' + ', '.join(c['nome'] for c in u_['colunas']) + ', que organizam as contas de acesso e seu vínculo com os colaboradores. A senha nunca é guardada em texto: o campo SENHA recebe o hash PBKDF2.', 'left')
    fp_ = esq['FORMULARIOS_PERGUNTAS']
    m.p('A tabela FORMULARIOS_PERGUNTAS tem os campos ' + ', '.join(c['nome'] for c in fp_['colunas']) + ', que cobrem o identificador da pergunta, o formulário correspondente, o texto, o tipo de resposta, a ordem de exibição e a obrigatoriedade de preenchimento.', 'left')

    m.h3('4.3.3. Tipos de dados')
    cont = {}
    for t in esq.values():
        for c in t['colunas']:
            cont[tipo_base(c['tipo'])] = cont.get(tipo_base(c['tipo']), 0) + 1
    usos = {
        'INT': 'identificadores, referências entre tabelas e quantidades',
        'VARCHAR': 'nomes, e-mails, situações, códigos e caminhos de arquivos',
        'DATETIME': 'instantes de eventos (batida, publicação, decisão), guardados em UTC',
        'BOOLEAN': 'indicadores de situação (ativo, obrigatório, anônimo)',
        'DATE': 'datas (nascimento, admissão, início e fim de períodos)',
        'TEXT': 'descrições, justificativas, observações e conteúdos',
        'SMALLINT': 'números pequenos (versão do holerite, ordem das perguntas, minutos)',
        'CHAR': 'textos de tamanho fixo (CPF com 11 dígitos, CEP, UF e hash de token)',
        'TINYINT': 'números de faixa pequena (mês, dia de pagamento)',
        'BIGINT': 'identificadores de tabelas que crescem muito (auditoria, filas)',
        'DECIMAL': 'valores com casas decimais (carga horária, horas e quantidade do banco de horas)',
        'TIME': 'horários do dia (horário padrão de trabalho e horas do atestado)',
        'JSON': 'dados estruturados (prévia da importação, parâmetros de tarefas e carga do e-mail)',
        'YEAR': 'ano de referência (holerite e exceção de pagamento)',
        'MEDIUMTEXT': 'texto longo (conteúdo de módulo de treinamento)',
    }
    m.p(f'Os tipos de dados foram definidos conforme a natureza da informação e os recursos do MySQL. A Tabela {m.n_tab + 1} mostra os tipos usados e quantas colunas usam cada um; a contagem foi feita no esquema real.')
    m.tabela(['Tipo', 'Colunas', 'Uso'], [[k, str(v), usos.get(k, '')] for k, v in sorted(cont.items(), key=lambda x: -x[1])], [2.6, 1.8, 11.5], tamanho=9, titulo='Tipos de dados usados no banco', centralizar=(1,))
    m.p('Além do tipo, cada coluna tem restrições que impedem valores inválidos. O banco tem **165 restrições CHECK** (por exemplo, o status do pedido de benefício só aceita PENDENTE, APROVADO, RECUSADO ou CANCELADO, e um benefício só pode estar ativo se estiver aprovado), 45 restrições de unicidade (e-mail corporativo e matrícula do funcionário, entre outras) e 36 gatilhos (triggers) que validam regras que um CHECK não alcança, como a ordem das batidas e a consistência das datas. Os horários de eventos são guardados em UTC e convertidos para o fuso de Brasília na exibição.')

    m.h3('4.3.4. Chaves primárias')
    m.p('As chaves primárias identificam unicamente cada registro de uma tabela e permitem referenciá-lo de forma consistente. Nas 48 tabelas, a chave primária é sempre **de uma única coluna**, e na maioria é um inteiro gerado automaticamente pelo banco (AUTO_INCREMENT), com o nome ID_ seguido do nome da entidade. Exemplos: ID_FUNCIONARIO em FUNCIONARIOS, ID_PONTO em PONTOS, ID_TREINAMENTO em TREINAMENTOS, ID_FORMULARIO em FORMULARIOS, ID_AVISO em AVISOS, ID_BENEFICIO em BENEFICIOS e ID_FERIAS em FERIAS.', 'left')
    m.p('Existem três exceções, todas justificadas: SEQUENCIAS usa o próprio nome da sequência (NOME) como chave; CONFIGURACOES_EMPRESA tem uma linha única, com a chave fixa em 1 (uma restrição CHECK recusa qualquer outro valor); e FORMULARIOS_PARTICIPACOES usa um identificador universal (UUID versão 4, CHAR(36)), cuja ordem é aleatória, para que o registro de quem participou de um formulário anônimo não revele a ordem em que as pessoas responderam.', 'left')
    m.p('Nas tabelas associativas, como BENEFICIOS_FUNCIONARIOS, TREINAMENTOS_FUNCIONARIOS e AVISOS_VISUALIZACOES, a chave primária é um identificador próprio, e a unicidade do par (por exemplo, uma visualização por pessoa e aviso) é garantida por uma restrição UNIQUE à parte.')

    m.h3('4.3.5. Chaves estrangeiras')
    todas_fk = []
    for nome, t in esq.items():
        for col, tab, colref in t['fks']:
            todas_fk.append((nome, col, tab, colref))
    m.p(f'As chaves estrangeiras estabelecem os relacionamentos entre as tabelas e garantem que os registros associados correspondam a entidades existentes, preservando a integridade referencial. O banco tem **{len(todas_fk)} chaves estrangeiras**, listadas na Tabela {m.n_tab + 1} a partir do esquema real. Elas impedem, por exemplo, registrar um ponto, um holerite ou um benefício para um funcionário que não existe, o que foi comprovado no caso de teste CT13.')
    m.tabela(['Tabela e coluna de origem', 'Tabela e coluna referenciada'], [[f'{a}.{b}', f'{c}.{d}'] for a, b, c, d in todas_fk], [8.0, 7.9], tamanho=8.5, titulo=f'As {len(todas_fk)} chaves estrangeiras do banco de dados')
    m.p('As regras de integridade seguem as regras de negócio: restrições NOT NULL, UNIQUE, CHECK e FOREIGN KEY impedem referências inválidas sem bloquear operações legítimas.')

    m.h3('4.3.6. Funções e procedures')
    m.p('Além das tabelas, o banco tem **8 funções** (FN_CALCULAR_HORAS_PONTO, FN_CALCULAR_HORAS_TRABALHADAS, FN_CALCULAR_PERCENTUAL_TREINAMENTO, FN_CALCULAR_SALDO_BANCO_HORAS, FN_CALCULAR_TEMPO_EMPRESA_DIAS, FN_CONTAR_AVISOS_NAO_LIDOS, FN_VERIFICAR_CONSISTENCIA_PONTO e FN_VERIFICAR_TREINAMENTO_CONCLUIDO) e **28 procedures** (script V007), que cobrem os fluxos principais: registrar batida, pedir e decidir ajuste de ponto, pedir e decidir férias, publicar holerite, enviar e decidir atestado, pedir e decidir benefício, registrar, contestar e responder advertência, concluir módulo de treinamento, encerrar formulário, agendar e efetivar desligamento, cadastrar funcionário e cargo, entre outros.', 'left')
    m.p('A API não chama as procedures: elas são a interface transacional do banco, para quem precisa operar o banco diretamente (o grupo do banco, a banca, quem executa SQL à mão). Cada uma aplica as mesmas regras e produz os mesmos efeitos no banco que o caso de uso correspondente da API, abre a própria transação e a desfaz ao recusar uma operação (recusas de negócio usam o SQLSTATE 45000).')

    # ------------------------------------------------------------ 5
    m.h1('5. ARQUITETURA DA SOLUÇÃO')
    m.p('A arquitetura da solução organiza os componentes responsáveis pela interface, pelo processamento das regras de negócio e pelo armazenamento dos dados. Essa separação facilita a manutenção, os testes e a evolução da aplicação. As tecnologias abaixo são as efetivamente usadas, com as versões lidas dos arquivos de dependências do projeto em 02/12/2026.')

    m.h2('5.1. Tecnologias utilizadas')
    m.tabela(['Tecnologia', 'Versão', 'Para que serve no projeto'], [
        ['React', '19.3.1', 'Biblioteca de interface do front-end'],
        ['TypeScript', '6.0.3', 'Linguagem do front-end, com tipos'],
        ['Vite', '8.3.5', 'Servidor de desenvolvimento e empacotador do front-end'],
        ['Tailwind CSS', '4.3.3', 'Estilos da interface'],
        ['React Router', '8.5.1', 'Navegação e proteção das rotas por perfil'],
        ['TanStack Query', '5.105.0', 'Chamadas à API, cache e atualização dos dados na tela'],
        ['openapi-fetch e openapi-react-query', '0.17.0 e 0.5.4', 'Cliente da API com tipos gerados a partir do contrato OpenAPI'],
        ['React Hook Form e Zod', '7.91.0 e 4.6.7', 'Formulários e validação dos campos'],
        ['Base UI', '1.9.0', 'Componentes acessíveis (janelas, listas, abas)'],
        ['lucide-react', '1.65.0', 'Ícones'],
    ], [5.0, 3.0, 7.9], tamanho=9, titulo='Tecnologias do front-end')
    m.tabela(['Tecnologia', 'Versão', 'Para que serve no projeto'], [
        ['C# e ASP.NET Core', '.NET 10', 'Linguagem e plataforma da API'],
        ['Entity Framework Core', '9.0.22', 'Acesso ao banco de dados'],
        ['Pomelo.EntityFrameworkCore.MySql e MySqlConnector', '9.0.0 e 2.6.2', 'Conexão do Entity Framework com o MySQL'],
        ['Microsoft.AspNetCore.Authentication.JwtBearer', '10.0.14', 'Autenticação por token JWT'],
        ['Azure.Storage.Blobs', '12.30.1', 'Armazenamento de arquivos (holerites, documentos, certificados), com links temporários'],
        ['MailKit', '4.18.1', 'Envio de e-mails por SMTP'],
        ['PBKDF2 (PasswordHasher do ASP.NET Core)', 'do .NET 10', 'Hash das senhas'],
        ['OpenAPI', '3.1, contrato 0.3.0', 'Contrato da API: 226 operações, fonte de verdade para o front e o back'],
    ], [5.0, 3.0, 7.9], tamanho=9, titulo='Tecnologias do back-end')
    m.tabela(['Tecnologia', 'Versão', 'Para que serve no projeto'], [
        ['MySQL', '8.4', 'Banco de dados relacional (tabelas InnoDB)'],
        ['Docker e Docker Compose', '—', 'Ambiente de desenvolvimento: sobe o MySQL, o Mailpit e o Azurite'],
        ['Mailpit', 'v1.31.6', 'Servidor SMTP de teste: recebe os e-mails do sistema sem enviá-los'],
        ['Azurite', '3.37.0', 'Emulador local do armazenamento de arquivos do Azure'],
        ['Microsoft Azure', '—', 'Hospedagem de demonstração: App Service (Linux), Azure Database for MySQL Flexible Server e Blob Storage'],
        ['Azure CLI', '2.94.0', 'Criação e publicação do ambiente no Azure'],
        ['Node.js', '24 (LTS)', 'Servidor do site no Azure: entrega o build do front-end com os cabeçalhos de segurança'],
        ['xUnit e Testcontainers', '2.9.3 e 4.16.0', 'Testes do back-end, inclusive com um MySQL real em contêiner'],
        ['Vitest, Testing Library e MSW', '5.0.5, —, 3.0.3', 'Testes do front-end, com a API simulada'],
        ['ESLint e Prettier', '10.14.0 e 3.9.10', 'Verificação e formatação do código do front-end'],
        ['Playwright (playwright-core)', '1.64.1', 'Verificação da política de segurança do site no navegador'],
        ['Figma', '—', 'Protótipos das telas'],
        ['Git e GitHub', '—', 'Controle de versão e pull requests'],
    ], [5.0, 3.0, 7.9], tamanho=9, titulo='Banco de dados, infraestrutura de apoio e qualidade')

    m.h2('5.2. Infraestrutura necessária')
    m.p(f'A infraestrutura fornece os recursos necessários para desenvolver, executar e manter a aplicação. A Tabela {m.n_tab + 1} compara o que foi previsto com o que existe de fato. Em 07/12/2026 foi feita uma **implantação de demonstração no Microsoft Azure**, em uma assinatura de estudante (Azure for Students), na região Espanha Central: a API e o site rodam em um plano do App Service para Linux (nível P0v3), o banco é um MySQL Flexible Server 8.4 (nível Burstable B1ms, com 1 vCore, 2 GiB e 20 GB de disco) e os arquivos ficam em uma conta de armazenamento do Azure. O custo estimado foi de cerca de US$ 2,7 por dia, pago com o crédito da assinatura. O ambiente é temporário: foi criado para o teste e para a apresentação, e não é de produção.')
    m.p('A assinatura de estudante impôs limites que explicam escolhas diferentes das previstas. Ela só permite criar recursos em três regiões, e o MySQL só estava disponível para ela na Espanha Central, onde tudo ficou. O Azure Static Web Apps, previsto para o site, não existe nessas regiões; por isso o site roda como um pequeno aplicativo Node, no mesmo plano da API, que mantém os mesmos cabeçalhos de segurança. E o plano de entrada (Basic) estava sem capacidade na região naquele dia, o que levou ao nível P0v3.')
    m.tabela(['Componente', 'Previsto', 'Situação'], [
        ['Ambiente de desenvolvimento', 'Máquinas dos integrantes', 'Realizado: Docker Compose sobe o MySQL 8.4, o Mailpit e o Azurite; a API roda com dotnet e o site com Vite'],
        ['Hospedagem da aplicação', 'Serviço de nuvem (Azure)', 'Realizado como demonstração: Azure App Service para Linux (plano P0v3, Espanha Central), com a API (.NET 10) e o site (Node 24) em aplicativos separados, HTTPS obrigatório e Always On'],
        ['Banco de dados', 'Instância gerenciada na nuvem', 'Realizado: Azure Database for MySQL Flexible Server 8.4, sem alta disponibilidade, com usuário próprio da API; no desenvolvimento local, MySQL 8.4 em contêiner'],
        ['Armazenamento de arquivos', 'Armazenamento protegido para holerites e certificados', 'Realizado: Azure Blob Storage (contêiner privado, links temporários de leitura); no desenvolvimento local, o Azurite'],
        ['Envio de e-mails', 'Provedor SMTP', 'Realizado: SMTP do Gmail com senha de aplicativo (25 e-mails enviados no teste); no desenvolvimento local, o Mailpit'],
        ['Rede segura (HTTPS)', 'Conexão segura entre site, API e banco', 'Realizado no Azure: HTTPS obrigatório (TLS 1.2 ou superior e HSTS) entre navegador, site e API, e TLS exigido na conexão com o banco; no desenvolvimento local, HTTP'],
        ['Backup e recuperação', 'Rotinas de backup', 'Parcial: o MySQL do Azure faz backup automático (retenção de 1 dia, configurada); a restauração não foi testada e não há rotina de backup própria para os arquivos'],
        ['Ambiente de testes', 'Ambiente para validar antes da implantação', 'Realizado: os testes de integração criam um MySQL real em contêiner e aplicam os mesmos scripts'],
    ], [3.6, 4.5, 7.8], tamanho=9, titulo='Infraestrutura prevista e situação real', coluna_situacao=None)
    m.p('A capacidade de produção deverá ser definida de acordo com a quantidade estimada de usuários, o volume de dados e os requisitos de desempenho. A do ambiente de demonstração foi dimensionada para uma apresentação: uma instância única e sem alta disponibilidade.')

    m.h2('5.3. Estrutura da aplicação')
    m.p('A aplicação é organizada em três camadas principais:', manter=True)
    m.lista([
        '**Camada de apresentação:** o site em React, responsável pelas telas, formulários, menus e interações. O código é organizado por funcionalidade (autenticação, colaboradores, ponto, formulários, treinamentos, holerites, avisos, benefícios, férias, advertências, documentos, importação, auditoria, cadastros, painel e equipe).',
        '**Camada de lógica de negócio:** a API em ASP.NET Core, responsável pelas regras de funcionamento, validações, controle de permissões e processamento das operações. É dividida em quatro projetos: **Api** (rotas, autenticação e tratamento de erros), **Application** (casos de uso), **Domain** (entidades e regras puras, sem dependência de banco) e **Infrastructure** (Entity Framework, MySQL, arquivos, e-mails e tarefas em segundo plano).',
        '**Camada de dados:** o MySQL, com tabelas, restrições, gatilhos, funções e procedures, acessado pela API pela camada Infrastructure.',
    ])
    m.p('Essa separação permite que alterações na interface sejam feitas sem modificar as regras de negócio ou a estrutura de armazenamento. O elo entre front-end e back-end é o **contrato OpenAPI** (arquivo contrato/openapi.yaml): ele descreve as 226 operações e é a fonte de verdade; o front gera seus tipos a partir dele, e um teste do back-end confere que a API publica exatamente o que o contrato descreve.')

    m.h2('5.4. Camadas do sistema')
    m.p('A arquitetura contempla as seguintes camadas e responsabilidades:', manter=True)
    m.tabela(['Camada', 'Responsabilidade', 'Como é feita no projeto'], [
        ['Interface do usuário', 'Apresentar as telas e receber as informações inseridas.', 'React e TypeScript, com validação dos campos antes do envio'],
        ['Aplicação', 'Coordenar as operações solicitadas pelos usuários.', 'Projeto Application: um caso de uso por operação'],
        ['Regras de negócio', 'Validar dados e aplicar as regras administrativas.', 'Projeto Domain e Application; reforçadas no banco por CHECK e gatilhos'],
        ['Acesso a dados', 'Executar consultas e operações no banco de dados.', 'Projeto Infrastructure, com Entity Framework Core'],
        ['Banco de dados', 'Armazenar informações e garantir integridade referencial.', 'MySQL 8.4, 72 chaves estrangeiras'],
        ['Armazenamento de arquivos', 'Manter documentos e certificados com acesso controlado.', 'Armazenamento de objetos (Azurite no desenvolvimento); o acesso é por link temporário'],
        ['Segurança', 'Aplicar autenticação, autorização e proteção das informações.', 'JWT, perfis por rota, limite de tentativas de login, CORS, política de segurança de conteúdo e auditoria'],
    ], [3.4, 5.6, 6.9], tamanho=9, titulo='Camadas do sistema')
    m.p('No fluxo geral, a ação do usuário na interface é enviada à API, validada pelas regras de negócio e encaminhada ao banco, e o resultado volta à interface. Por exemplo, o registro de ponto (CT05) percorre os passos:', manter=True)
    m.numerada([
        'O funcionário clica no botão da próxima batida (por exemplo, “Registrar entrada”).',
        'O site envia à API o pedido POST /api/eu/ponto/marcacoes, com o token JWT e o tipo de batida que a tela esperava.',
        'A API confere o token e o perfil e chama o caso de uso, que confere se aquele é de fato o próximo tipo; se a sequência mudou, responde 409.',
        'O caso de uso grava a batida com a hora do servidor; o banco valida a linha (restrições e gatilhos).',
        'A API responde 201 com o cartão do dia atualizado, e a tela mostra o novo horário e o próximo botão.',
    ])

    m.h2('5.5. Segurança')
    m.p('A segurança foi tratada em várias camadas:', manter=True)
    m.lista([
        '**Senhas:** hash PBKDF2, nunca em texto; links de convite e de redefinição e tokens de renovação são guardados apenas como hash.',
        '**Sessão:** token de acesso JWT com validade de 15 minutos e token de renovação de 7 dias, que pode ser revogado ao sair.',
        '**Login:** limite de 5 tentativas por minuto por IP e mensagem idêntica para e-mail inexistente e senha errada (caso CT02).',
        '**Autorização:** as rotas são separadas por perfil (/api/eu, /api/gestor e /api/rh) e a API responde 403 a quem não tem o perfil, e cada pessoa só alcança os próprios dados (CT10 e CT12).',
        '**Site:** CORS restrito às origens permitidas e política de segurança de conteúdo (CSP) com default-src ‘self’ (0 violações no navegador).',
        '**Arquivos e candidatura pública:** holerites, documentos e certificados usam links temporários; a candidatura pública tem anti-robô (Cloudflare Turnstile).',
        '**Rastreabilidade:** o log de auditoria registra entradas, criações, downloads, alterações e acessos negados, com data, perfil e IP.',
        '**Segredos:** chave do JWT e senhas ficam fora do repositório (user-secrets ou variáveis de ambiente).',
    ])
