# Capitulos 8 a 10, referencias e apendice
import os
import datetime
from lib import *
from PIL import Image, ImageChops

CASOS = [
    ('CT01', 'Login', 'Informar credenciais válidas.', 'O sistema deverá permitir o acesso conforme as permissões do usuário.'),
    ('CT02', 'Login', 'Informar uma senha incorreta.', 'O sistema deverá impedir o acesso e apresentar uma mensagem de erro.'),
    ('CT03', 'Cadastro de funcionários', 'Preencher os campos obrigatórios com dados válidos.', 'O sistema deverá cadastrar o funcionário corretamente.'),
    ('CT04', 'Cadastro de funcionários', 'Tentar cadastrar um registro sem os campos obrigatórios.', 'O sistema deverá informar os campos que precisam ser preenchidos.'),
    ('CT05', 'Controle de ponto', 'Registrar um ponto com informações válidas.', 'O sistema deverá armazenar o registro associado ao funcionário.'),
    ('CT06', 'Manutenção de ponto', 'Solicitar a correção de um registro com justificativa.', 'O sistema deverá registrar a solicitação e seu status inicial.'),
    ('CT07', 'Treinamentos', 'Associar um funcionário a um treinamento.', 'O sistema deverá registrar a participação corretamente.'),
    ('CT08', 'Formulários', 'Enviar respostas a um formulário válido.', 'O sistema deverá armazenar as respostas vinculadas ao formulário, às perguntas e ao funcionário.'),
    ('CT09', 'Benefícios', 'Associar um benefício a um funcionário.', 'O sistema deverá registrar o vínculo entre as entidades.'),
    ('CT10', 'Holerites', 'Consultar um holerite com autorização.', 'O sistema deverá disponibilizar o documento correspondente.'),
    ('CT11', 'Avisos', 'Consultar um aviso publicado.', 'O sistema deverá apresentar o conteúdo e as informações pertinentes.'),
    ('CT12', 'Controle de acesso', 'Tentar acessar uma funcionalidade sem permissão.', 'O sistema deverá bloquear a operação não autorizada.'),
    ('CT13', 'Integridade do banco', 'Tentar inserir uma referência a um funcionário inexistente.', 'O sistema deverá impedir a operação quando houver restrição de integridade aplicável.'),
]

# CT -> [(arquivo, legenda, modo, largura_cm)]  modo: cheia | sem_menu | cartao | painel
EVIDENCIAS = {
    'CT01': [('ct01-funcionario.png', 'CT01: funcionário Lucas Pereira na tela inicial do seu perfil, logo após entrar', 'cheia', 15.9)],
    'CT02': [('ct02-senha-incorreta.png', 'CT02: login com senha incorreta; a tela permanece em “Entrar” e mostra o erro', 'cartao', 8.0)],
    'CT03': [('ct03-formulario-preenchido.png', 'CT03: formulário de cadastro preenchido, antes de salvar', 'painel', 6.4),
             ('ct03-depois.png', 'CT03: lista de colaboradores depois do cadastro (a nova pessoa fica em “Em admissão”)', 'sem_menu', 15.9)],
    'CT04': [('ct04-campos-obrigatorios.png', 'CT04: formulário enviado vazio; os campos obrigatórios são marcados com a mensagem de cada um', 'painel', 6.4)],
    'CT05': [('ct05-ponto-registrado.png', 'CT05: ponto do dia depois de registrar a entrada; o botão seguinte passa a ser “Registrar saída para almoço”', 'sem_menu', 15.9)],
    'CT06': [('ct06-pedido-preenchido.png', 'CT06: pedido de ajuste de ponto preenchido, com a justificativa, antes de enviar', 'painel', 13.0),
             ('ct06-pedido-enviado.png', 'CT06: depois do envio, o pedido aparece em “Meus pedidos de ajuste” aguardando a análise do gestor', 'sem_menu', 15.9)],
    'CT07': [('ct07-inscricao.png', 'CT07: inscrição no treinamento confirmada na lista de treinamentos disponíveis', 'sem_menu', 15.9)],
    'CT08': [('ct08-preenchido.png', 'CT08: primeira pergunta do formulário de admissão respondida', 'sem_menu', 15.9),
             ('ct08-enviado.png', 'CT08: formulário enviado e movido para “Respondidos”', 'sem_menu', 15.9)],
    'CT09': [('ct09-pedido.png', 'CT09: pedido de adesão ao plano odontológico, preenchido antes de enviar', 'sem_menu', 15.9),
             ('ct09-pedido-enviado.png', 'CT09: o pedido enviado aparece em “Seus pedidos”, ainda pendente', 'sem_menu', 15.9),
             ('ct09-rh-aprovado.png', 'CT09: a Helena Martins (RH) aprova o pedido na tela de pedidos de benefícios', 'sem_menu', 15.9)],
    'CT10': [('ct10-lista.png', 'CT10: lista de holerites do funcionário', 'sem_menu', 15.9),
             ('ct10-baixado.png', 'CT10: depois do clique em “Baixar PDF”', 'sem_menu', 15.9)],
    'CT11': [('ct11-aviso-aberto.png', 'CT11: aviso aberto na tela; a visualização é registrada', 'sem_menu', 15.9)],
    'CT12': [('ct12-bloqueado-tela.png', 'CT12: o funcionário abre um endereço do RH e recebe o aviso de falta de permissão', 'cheia', 15.9)],
}

REFERENCIAS = [
    'BRASIL. Lei nº 13.709, de 14 de agosto de 2018. Lei Geral de Proteção de Dados Pessoais (LGPD). Brasília, DF, 2018.',
    'BRASIL. Decreto-Lei nº 5.452, de 1º de maio de 1943. Consolidação das Leis do Trabalho (CLT). Rio de Janeiro, 1943.',
    'BRASIL. Ministério do Trabalho e Previdência. Portaria MTP nº 671, de 8 de novembro de 2021. Brasília, DF, 2021.',
    'FIGMA. Figma: ferramenta de design e prototipação de interfaces. Disponível em: https://www.figma.com/. Acesso em: 14 out. 2026.',
    'IETF. RFC 7519: JSON Web Token (JWT). Disponível em: https://www.rfc-editor.org/rfc/rfc7519. Acesso em: 6 out. 2026.',
    'MICROSOFT. Documentação do ASP.NET Core. Disponível em: https://learn.microsoft.com/aspnet/core/. Acesso em: 6 out. 2026.',
    'MICROSOFT. Documentação do Entity Framework Core. Disponível em: https://learn.microsoft.com/ef/core/. Acesso em: 6 out. 2026.',
    'OPENAPI INITIATIVE. OpenAPI Specification v3.1.0. Disponível em: https://spec.openapis.org/oas/v3.1.0. Acesso em: 6 out. 2026.',
    'ORACLE. MySQL 8.4 Reference Manual. Disponível em: https://dev.mysql.com/doc/refman/8.4/en/. Acesso em: 6 out. 2026.',
    'PRESSMAN, Roger S.; MAXIM, Bruce R. Engenharia de software: uma abordagem profissional. 8. ed. Porto Alegre: AMGH, 2016.',
    'REACT. Documentação do React. Disponível em: https://react.dev/. Acesso em: 6 out. 2026.',
    'SOMMERVILLE, Ian. Engenharia de software. 10. ed. São Paulo: Pearson, 2018.',
]


def _autocrop(img, margem=28):
    """Corta a faixa de fundo claro em volta do conteudo (usada nas telas de cartao centralizado)."""
    rgb = img.convert('RGB')
    fundo = Image.new('RGB', rgb.size, rgb.getpixel((2, 2)))
    caixa = ImageChops.difference(rgb, fundo).point(lambda v: 255 if v > 6 else 0).getbbox()
    if not caixa:
        return img
    x0, y0, x1, y1 = caixa
    return img.crop((max(0, x0 - margem), max(0, y0 - margem), min(rgb.width, x1 + margem), min(rgb.height, y1 + margem)))


def _preparar(ctx, arquivo, modo):
    origem = os.path.join(ctx['evid'], arquivo)
    pasta = os.path.join(ctx['tmp'], 'evid')
    os.makedirs(pasta, exist_ok=True)
    destino = os.path.join(pasta, arquivo)
    im = Image.open(origem)
    if modo == 'sem_menu':
        im = aparar_fundo(im.crop((232, 0, im.width - 4, im.height)))
    elif modo == 'cartao':
        im = _autocrop(im)
    im.save(destino)
    return destino


def _quando(iso):
    d = datetime.datetime.strptime(iso[:19], '%Y-%m-%dT%H:%M:%S') - datetime.timedelta(hours=3)
    return d.strftime('%d/%m/%Y %H:%M')


def construir(m, ctx):
    res = ctx['resultados']
    esq = ctx['esquema']
    modulos = ctx['modulos']
    unicas = ctx['unicas']

    # ------------------------------------------------------------ 8
    m.h1('8. TESTES')
    m.p('A etapa de testes tem como objetivo verificar se as funcionalidades da Aplicação Automatizada de Recursos Humanos operam conforme os requisitos definidos. Os testes avaliam o comportamento das telas, a validação dos dados, as regras de negócio, os relacionamentos do banco de dados e as permissões de acesso. Os resultados foram documentados para identificar falhas, registrar correções e verificar se o sistema atende aos comportamentos esperados.')

    m.h2('8.1. Estratégia de testes')
    m.p('Os testes foram feitos em dois níveis. O primeiro é o dos **testes automatizados**, que fazem parte do código e são executados a cada mudança. O segundo é o dos **13 casos de teste** deste capítulo, executados de ponta a ponta no sistema em funcionamento, e é ele que comprova os requisitos para quem lê este documento.')
    m.p(f'A Tabela {m.n_tab + 1} resume os testes automatizados. A suíte de integração do back-end sobe um MySQL real em contêiner e aplica os mesmos scripts do banco, de modo que as regras de integridade e os gatilhos são exercitados de verdade. O back-end não foi alterado desde a última execução completa.', manter=True)
    m.tabela(['Camada', 'Ferramentas', 'Testes', 'Resultado'], [
        ['Back-end: domínio', 'xUnit', '151', 'Todos passaram'],
        ['Back-end: aplicação', 'xUnit', '1.299', 'Todos passaram'],
        ['Back-end: integração', 'xUnit e Testcontainers (MySQL 8.4 real)', '3.013', 'Todos passaram (47 min 55 s)'],
        ['Front-end', 'Vitest, Testing Library e MSW', '1.270 (126 arquivos)', 'Todos passaram'],
        ['Política de segurança do site (CSP)', 'Playwright, em navegador real', '1 verificação', '0 violações'],
    ], [4.0, 5.2, 3.1, 3.6], tamanho=9, titulo='Testes automatizados (total: 5.733 testes, além da verificação da CSP)', centralizar=(2,))
    m.p('**Como os casos de teste foram executados.** Em 02/12/2026, no ambiente local descrito no capítulo 5 (Docker com MySQL 8.4, Azurite e Mailpit; API em .NET; site servido pelo Vite) e com o banco carregado pelo seed de demonstração, que usa pessoas e dados fictícios. Cada caso foi executado por um roteiro que dirige um navegador real (Microsoft Edge, por meio do Playwright), usa as telas do sistema como um usuário usaria e confere o resultado na API e diretamente no banco de dados. As capturas de tela da seção 8.4 foram tiradas durante essas execuções. Nenhum caso foi marcado como aprovado antes de ser executado. Além desses dois níveis, o sistema publicado no Azure passou, em 07/12/2026, por uma verificação própria (seção 8.5).')

    m.h2('8.2. Casos de teste')
    m.p(f'Os casos de teste abaixo validam as funcionalidades centrais da aplicação. A Tabela {m.n_tab + 1} apresenta o procedimento e o resultado esperado de cada um.', manter=True)
    m.tabela(['ID', 'Funcionalidade', 'Procedimento', 'Resultado esperado'], [list(c) for c in CASOS], [1.4, 3.1, 5.4, 6.0], tamanho=9, coluna_id=True, titulo='Casos de teste')

    m.h2('8.3. Resultado esperado')
    m.p('Espera-se que os testes confirmem o funcionamento adequado das funcionalidades implementadas, a consistência dos dados armazenados e o cumprimento das regras de acesso estabelecidas.')
    m.p('Os testes também devem permitir identificar falhas de validação, problemas nos relacionamentos entre tabelas e inconsistências na interação entre o front-end, o back-end e o banco de dados.')

    m.h2('8.4. Resultado obtido')
    aprovados = sum(1 for c in CASOS if res[c[0]]['status'] == 'Aprovado')
    m.p(f'Dos {len(CASOS)} casos de teste, **{aprovados} foram executados com resultado aprovado**. Um deles, o CT08, foi **reprovado na primeira execução** e só foi aprovado depois de corrigido um defeito real do front-end (detalhado abaixo da tabela). A Tabela {m.n_tab + 1} traz, para cada caso, o comportamento observado, o status e o momento da execução (horário de Brasília).', manter=True)
    linhas = []
    for c in CASOS:
        r = res[c[0]]
        linhas.append([c[0], r['obtido'], r['status'] + '\n' + _quando(r['executadoEm'])])
    m.tabela(['ID', 'Resultado obtido', 'Status'], linhas, [1.4, 11.8, 2.7], tamanho=9, coluna_id=True, coluna_situacao=2, titulo='Resultado obtido na execução dos casos de teste')
    m.p('**Observações sobre as execuções.**', manter=True)
    m.lista([
        '**CT08.** ' + res['CT08']['observacao'],
        '**CT13.** ' + res['CT13']['observacao'],
        '**Capturas de tela.** A logo do sistema foi trocada e ampliada durante esta etapa; por isso as imagens de evidência mostram pequenas diferenças na logo do menu lateral, sem relação com os resultados.',
        '**CT03, CT04, CT06 e CT09.** As imagens do formulário de cadastro (CT03 e CT04), do pedido de ajuste (CT06) e do pedido de benefício (CT09) foram refeitas depois das execuções, com o navegador em português, para mostrar as datas no formato dia/mês/ano. Elas reproduzem os mesmos dados preenchidos na execução e não enviam nada de novo ao sistema (a do CT09 foi feita num banco recém-criado com os mesmos dados de demonstração).',
    ])

    m.h3('8.4.1. Evidências')
    m.p('As imagens a seguir são as evidências de cada caso. O CT13 não tem imagem, porque o teste foi feito diretamente no banco de dados e a saída do MySQL está transcrita na tabela acima.')
    for c in CASOS:
        cid = c[0]
        if cid not in EVIDENCIAS:
            continue
        m.rotulo(f'{cid} – {c[1]}')
        for arquivo, legenda, modo, largura in EVIDENCIAS[cid]:
            caminho = _preparar(ctx, arquivo, modo)
            m.figura(caminho, largura, legenda, 'Fonte: captura da execução do caso de teste, com dados fictícios.', altura_max_cm=11.5 if modo != 'painel' else 10.5)

    m.h2('8.5. Verificação no ambiente do Azure')
    m.p(f'Em 07/12/2026 o sistema foi publicado em um ambiente de demonstração no Microsoft Azure (seção 5.2) e passou por uma verificação feita no ambiente publicado, e não no computador de desenvolvimento. Ela não repete os 13 casos de teste: confere que a hospedagem, o banco, o armazenamento de arquivos, o envio de e-mails e a segurança do site funcionam fora do ambiente local. A Tabela {m.n_tab + 1} resume o que foi verificado.', manter=True)
    m.tabela(['Verificação', 'Como foi feita', 'Resultado'], [
        ['API no ar', 'Requisição GET /health à API publicada', 'Respondeu 200 (“status ok”)'],
        ['Banco de dados', 'Consulta ao MySQL do Azure depois da primeira subida da API', 'Os 7 scripts (V001 a V007) foram aplicados pela própria API; 49 tabelas (as 48 do sistema e a de controle de versões), 36 gatilhos, 8 funções e 28 procedures; os 7 hashes gravados no banco são iguais aos dos arquivos do repositório'],
        ['Dados de demonstração e arquivos', 'Seed de demonstração (68 instruções SQL) e envio de 24 holerites e 1 atestado pela API', 'Concluídos sem erro; os arquivos foram gravados no armazenamento (Blob) do Azure'],
        ['Tarefas agendadas', 'Consulta às tarefas do agendador (serviço em segundo plano) no banco do Azure', 'O agendador está rodando: as consolidações do banco de horas, as publicações de holerite e as limpezas aparecem como concluídas'],
        ['Vídeo de treinamento', 'Treinamento de teste criado pela API, com um vídeo MP4 enviado ao armazenamento do Azure; abertura da tela como funcionário, no navegador', 'O vídeo carregou do armazenamento, tocou e não houve violação da política de segurança nem erro no console'],
        ['Segurança do site', 'Requisições ao site publicado', 'O HTTP é redirecionado para HTTPS; a resposta traz a política de segurança de conteúdo (CSP), HSTS, X-Frame-Options, X-Content-Type-Options, Referrer-Policy e Permissions-Policy; uma rota do React responde 200 e um arquivo inexistente, 404'],
        ['CORS', 'Pedido de pré-verificação com a origem do site e com outra origem', 'Só a origem do site foi aceita'],
        ['Login', 'Entrada com a senha certa e com a errada', '200 e 401, respectivamente'],
        ['Limite de login por IP', 'Leitura do log da API depois de tentativas de login', 'O endereço registrado é o de quem chamou, e não o do servidor de borda do Azure'],
        ['Uso no navegador', 'Roteiro automatizado no Microsoft Edge: entrar como funcionário, F5, fechar e reabrir o navegador, baixar um holerite, sair, entrar como RH e abrir o painel', 'Todos os passos funcionaram, sem violações da política de segurança, sem erros no console e sem respostas 4xx ou 5xx inesperadas'],
        ['E-mail', 'Envio da fila por SMTP (Gmail com senha de aplicativo) e pedido de “esqueci minha senha” com o login do dono do projeto', '25 e-mails enviados, nenhum com falha; o e-mail de redefinição chegou, com o link para o site do Azure'],
        ['Tempo de resposta (RNF01)', 'Batida de ponto e leitura do cartão do dia, de um computador em Santos para o servidor na Espanha', 'Batida: 675 ms (uma medição). Leitura do cartão do dia: de 0,59 a 0,70 s (5 medições). Sem carga'],
    ], [3.4, 6.0, 6.5], tamanho=9, titulo='Verificações no ambiente publicado no Azure')
    m.p('**Observações sobre a verificação.**', manter=True)
    m.lista([
        'As contas usadas são as de demonstração, com dados fictícios e uma senha pública; por isso o ambiente é temporário.',
        'Os e-mails para as pessoas fictícias do ambiente de demonstração não têm destino real. O dono do projeto confirmou que voltaram como falha de entrega, como era esperado, e que o e-mail de redefinição de senha chegou na caixa dele com o endereço do site do Azure.',
        'A verificação no navegador foi feita por um roteiro automatizado, que também mede as violações da política de segurança, os erros no console e as respostas de erro.',
    ])

    m.h2('8.6. Limitações dos testes')
    m.p('Os resultados acima devem ser lidos com os seguintes limites:', manter=True)
    m.lista([
        'Os 13 casos de teste foram executados em ambiente local, com dados fictícios, por uma pessoa de cada vez e sem HTTPS. A verificação no Azure (seção 8.5) cobriu os fluxos principais do ambiente publicado, mas não repetiu os 13 casos e também não envolveu usuários reais.',
        'Os 13 casos cobrem os fluxos centrais, não todo o sistema; a cobertura ampla vem dos testes automatizados.',
        'Não foram feitos testes de carga, nem medição de disponibilidade (RNF02), nem auditoria de acessibilidade ou teste de usabilidade com pessoas. O tempo da batida de ponto (23 ms no ambiente local e 675 ms no Azure) foi medido uma única vez em cada ambiente, sem carga.',
        'Só foi usado um navegador baseado em Chromium (Microsoft Edge); o site não foi verificado em outros navegadores nem em celulares.',
        'Um teste do front-end (“recusar envia observação nula”, na tela de ponto da equipe) é sensível à carga do computador: falhou em execuções feitas com a máquina ocupada por outra suíte e passou sempre que foi executado sozinho e na execução completa com a máquina livre. Ele não foi alterado.',
        'O sistema não é um registrador de ponto homologado: não atende, por si só, à Portaria MTP nº 671/2021, e essa conformidade legal não foi avaliada.',
    ])

    # ------------------------------------------------------------ 9
    m.h1('9. MELHORIAS FUTURAS')
    m.p('Depois da implementação do escopo, algumas evoluções da lista original já foram entregues, e outras permanecem como melhorias. Já fazem parte do sistema: notificações por e-mail (convites, resultados de pedidos e lembretes), fluxos de aprovação (ajuste de ponto, férias, atestados e benefícios), registro detalhado das ações dos usuários no log de auditoria, recuperação de senha e painéis para cada perfil.')
    m.p('As melhorias que seguem em aberto, em ordem aproximada de prioridade, são:', manter=True)
    m.lista([
        '**Implantação de produção:** o ambiente do Azure foi de demonstração. A produção pede domínio próprio, mais de uma instância, banco com alta disponibilidade, backup restaurado em teste, e-mail por domínio próprio e monitoramento, para medir a disponibilidade (RNF02).',
        '**Perfil de administrador:** acrescentar o perfil Admin e, com ele, a máscara de CPF e RG para o RH (RN09).',
        '**Aplicativo móvel e ponto offline:** aplicativo para Android e iOS, interface adaptada a telas pequenas e registro de ponto sem internet, com sincronização e conferência pelo gestor (RF08 e RN05).',
        '**Semáforo e régua de advertências:** cálculo do semáforo por pessoa e aplicação automática da régua de consequências, com aprovação do RH (RF13, RF14, RN06 e RN07).',
        '**Clima organizacional:** termômetro diário de como a pessoa está se sentindo e alerta confidencial ao RH (RF19 e RN08).',
        '**Horas extras e absenteísmo:** alerta ao gestor acima de 2 horas extras no dia (RN01) e indicadores de absenteísmo e horas extras nos painéis e relatórios gerenciais (RF21).',
        '**Conformidade do ponto:** avaliação jurídica e adaptação ao registro eletrônico de ponto da Portaria MTP nº 671/2021 (comprovante, registrador homologado e tempo de guarda).',
        '**Integrações:** exportação direta para sistemas de folha de pagamento e assinatura digital de holerites, advertências e certificados.',
        '**Treinamentos com avaliação:** nota e prova ao final dos treinamentos, caso seja desejado (RF16).',
        '**Qualidade:** auditoria de acessibilidade, testes de usabilidade com pessoas, testes de carga e verificação em outros navegadores.',
        '**Menu lateral:** se desejado, alargar o menu para a frase da logo ficar maior.',
    ])
    m.p('Essas melhorias são possibilidades de evolução, fora da versão atual, a priorizar conforme as necessidades, os recursos e o retorno esperado.')

    # ------------------------------------------------------------ 10
    m.h1('10. CONCLUSÃO')
    m.p('O desenvolvimento da Aplicação Automatizada de Recursos Humanos resultou em um sistema web funcional, que centraliza em uma única solução processos de gestão de pessoas: cadastro de colaboradores, controle de ponto e banco de horas, férias, atestados, treinamentos e certificados, formulários, benefícios, holerites, avisos, advertências, documentos e auditoria. O sistema atende a três perfis (funcionário, gestor e RH) e é composto por um site em React, uma API em ASP.NET Core com 226 operações e um banco de dados MySQL com 48 tabelas.')
    m.p('A tabela a seguir retoma os objetivos específicos definidos na introdução e informa em que medida cada um foi alcançado.', manter=True)
    m.tabela(['Objetivo específico', 'Resultado'], [
        ['Implementar o cadastro e o gerenciamento de funcionários.', 'Alcançado: cadastro, ficha, importação por planilha, desligamento e readmissão (CT03 e CT04).'],
        ['Organizar cargos, setores, gestores e níveis de acesso.', 'Alcançado: cadastros de apoio e três perfis de acesso; o perfil Admin não foi criado.'],
        ['Disponibilizar o controle de ponto, banco de horas e manutenção de registros de jornada.', 'Alcançado: batidas, espelho, banco de horas, pedidos de ajuste e atestados (CT05 e CT06); o ponto offline não foi feito.'],
        ['Gerenciar treinamentos, participações e certificados.', 'Alcançado, sem nota nem prova (CT07).'],
        ['Permitir a criação de formulários, perguntas e registros de respostas.', 'Alcançado (CT08).'],
        ['Organizar os benefícios associados aos funcionários.', 'Alcançado (CT09).'],
        ['Disponibilizar registros de holerites e documentos.', 'Alcançado, com entrega por link temporário (CT10).'],
        ['Centralizar avisos internos e seus registros de visualização.', 'Alcançado (CT11).'],
        ['Permitir o gerenciamento de advertências.', 'Alcançado; o semáforo e a régua de consequências não foram feitos.'],
        ['Estruturar um banco de dados relacional que preserve a integridade das informações.', 'Alcançado: 72 chaves estrangeiras, 165 restrições CHECK e 36 gatilhos (CT13).'],
    ], [7.4, 8.5], tamanho=9, titulo='Objetivos específicos e resultado')
    m.p('A verificação foi feita em duas frentes: 5.733 testes automatizados que passam e 13 casos de teste executados no sistema em funcionamento, todos aprovados. A execução desses casos já rendeu um resultado concreto: o CT08 revelou um defeito real no envio de formulários e de holerites em lote, que foi corrigido antes da versão final.')
    m.p('Também é preciso registrar o que não foi concluído. A implantação no Azure foi apenas de demonstração (instância única e sem alta disponibilidade), e por isso a disponibilidade não foi medida e os 13 casos de teste foram executados em ambiente local. Não foram desenvolvidos o aplicativo móvel e o ponto offline, o perfil Admin, o semáforo e a régua de advertências, o termômetro diário de clima nem o alerta de horas extras. O capítulo 2 informa a situação de cada requisito, e o capítulo 9 reúne as melhorias que permanecem em aberto.')
    m.p('Em síntese, o projeto cumpriu o seu objetivo principal, que era entregar um sistema de RH integrado, com regras de negócio, controle de acesso e integridade de dados verificados na prática. O que resta é, em grande parte, o que depende de uma implantação de produção e de decisões sobre o escopo de uma próxima versão.')

    # ------------------------------------------------------------ referencias
    m.h1('REFERÊNCIAS BIBLIOGRÁFICAS')
    for r in REFERENCIAS:
        m.p(r, 'left', depois=8)

    # ------------------------------------------------------------ apendice
    m.h1('APÊNDICE A – DICIONÁRIO DE DADOS')
    m.p('O dicionário abaixo foi gerado a partir do esquema real do banco de dados (MySQL 8.4, scripts V001 a V007) e lista as 48 tabelas, com todas as colunas. Na coluna “Restrições”, **PK** indica chave primária, **AI** indica valor gerado automaticamente pelo banco, **FK** indica chave estrangeira (com a coluna referenciada) e **UNIQUE** indica restrição de unicidade; quando ela envolve mais de uma coluna, as demais são citadas. As restrições CHECK e os gatilhos estão nos scripts do repositório.')
    from c2 import FINALIDADES
    for nome_mod, tabelas in modulos:
        m.p(f'**{nome_mod}**', 'left', antes=10, depois=2, tamanho=11, manter=True)
        for t in tabelas:
            tab = esq[t]
            fks = {col: f'{tt}.{cc}' for col, tt, cc in tab['fks']}
            uniq = unicas.get(t, [])
            linhas = []
            for col in tab['colunas']:
                partes = []
                if col['nome'] in tab['pks']:
                    partes.append('PK')
                if col.get('auto'):
                    partes.append('AI')
                if col['nome'] in fks:
                    partes.append('FK → ' + fks[col['nome']])
                for u in uniq:
                    if col['nome'] in u:
                        outras = [x for x in u if x != col['nome']]
                        partes.append('UNIQUE' + (' (com ' + ', '.join(outras) + ')' if outras else ''))
                linhas.append([col['nome'], col['tipo'], 'Sim' if col['nulo'] else 'Não', ', '.join(partes)])
            m.rotulo(f'{t}: {FINALIDADES[t]}')
            m.tabela(['Coluna', 'Tipo', 'Nulo', 'Restrições'], linhas, [5.4, 3.0, 1.2, 6.3], tamanho=8.5, centralizar=(2,), manter_junta=True)
