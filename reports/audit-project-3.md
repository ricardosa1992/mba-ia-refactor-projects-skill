```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)
Files:   15 analyzed (3 empty __init__.py) | ~1158 lines of code
```

## Summary
CRITICAL: 4 | HIGH: 2 | MEDIUM: 9 | LOW: 7

## Findings

### [CRITICAL] Hardcoded Credentials (SECRET_KEY, SMTP, senhas de seed)
- **ID:** SEC-02
- **File:** `app.py:13`; `services/notification_service.py:9-10`; `seed.py:19, 26, 33`
- **Description:** A chave de sessão está escrita no entry point (`app.config['SECRET_KEY'] = 'supe****'`), o usuário e a senha do SMTP estão fixos no construtor de `NotificationService` (`self.email_user = 'task****'`, `self.email_password = 'senh****'`) e o seed grava senhas literais curtas para os três usuários, inclusive o admin. `python-dotenv` está declarado (`requirements.txt:6`), mas nada lê o ambiente.
- **Impact:** Quem tem acesso ao repositório tem a chave que assina sessões e a credencial da conta de email; a chave é a mesma em todos os ambientes, e o admin de demonstração entra com uma senha publicada no código.
- **Recommendation:** Mover `SECRET_KEY`, URI do banco e credenciais SMTP para um módulo `config` que lê variáveis de ambiente (com `.env` carregado por `python-dotenv` só em desenvolvimento e um `.env.example` com placeholders); sem `SECRET_KEY` em produção, a aplicação não sobe. Senhas do seed passam a vir do ambiente com padrão de desenvolvimento documentado. (Playbook: configuração via variáveis de ambiente)

### [CRITICAL] Missing Authentication / Authorization (rotas destrutivas, administrativas e token falso)
- **ID:** SEC-03
- **File:** `routes/user_routes.py:10, 42, 52, 71-72, 78, 92, 119-122, 134, 210`; `routes/task_routes.py:225`; `routes/report_routes.py:12, 103, 211`; `models/user.py:34-38`
- **Description:** Nenhuma rota verifica quem chama: não há `before_request`, decorator nem leitura do header `Authorization` no projeto. O login devolve `'fake-jwt-token-' + str(user.id)` (`user_routes.py:210`), previsível e nunca validado. `DELETE /users/<id>` (apaga também as tasks do usuário), `DELETE /tasks/<id>` e `DELETE /categories/<id>` são públicos; `PUT /users/<id>` altera dados, senha e papel de qualquer usuário. O cliente escolhe o próprio papel: `POST /users` grava `data.get('role', 'user')` (linhas 52, 78) e `PUT /users/<id>` grava `data['role']` (linhas 119-122), aceitando `admin`. `User.is_admin()` existe e nunca é chamado. Relatórios com dados de todos os usuários (`/reports/summary`, `/reports/user/<id>`) e a listagem `/users` também são abertos.
- **Impact:** Qualquer pessoa na rede apaga usuários, tasks e categorias, troca a senha de outro usuário, cria uma conta `admin` para si mesma ou forja o token de qualquer id trocando o número no final.
- **Recommendation:** Emitir um token assinado de verdade no login (por exemplo `itsdangerous` com a `SECRET_KEY` do ambiente) e validar o header `Authorization: Bearer` num middleware/decorator; exigir papel `admin` nas rotas destrutivas, nas de gestão de usuários (`POST`/`PUT`/`DELETE /users`) e nos relatórios. O cadastro passa a ignorar `role` vindo de quem não é admin. (Playbook: middleware de autenticação e autorização)
- **Contract:** `DELETE /tasks/<id>`, `DELETE /categories/<id>`, `GET /users`, `POST /users`, `PUT /users/<id>`, `DELETE /users/<id>`, `GET /reports/summary` e `GET /reports/user/<id>` passam a responder 401 sem token e 403 sem papel admin; o token do login muda de formato (deixa de ser `fake-jwt-token-<id>`).
- **Severity note:** CRITICAL pela regra de Ajuste: há rotas que apagam dados, alteram privilégios de outro usuário, deixam o cliente escolher o papel, e o token é previsível.

### [CRITICAL] Sensitive Data Exposure (hash de senha nas respostas)
- **ID:** SEC-04
- **File:** `models/user.py:21`; `routes/user_routes.py:33, 85, 129, 209`
- **Description:** `User.to_dict()` serializa o campo `password` (hash MD5). Esse dicionário é devolvido por `GET /users/<id>` (linha 33), `POST /users` (85), `PUT /users/<id>` (129) e `POST /login` (209).
- **Impact:** Qualquer cliente lê o hash MD5 de qualquer usuário com um `GET /users/<id>`; como o hash é MD5 sem salt (SEC-05), as senhas curtas são revertidas em segundos com tabelas prontas.
- **Recommendation:** Tirar `password` do `to_dict` (lista de campos permitidos na serialização) e nunca devolver o hash em nenhuma rota. (Playbook: serialização com lista de campos permitidos)
- **Contract:** o campo `password` some das respostas de `GET /users/<id>`, `POST /users`, `PUT /users/<id>` e `POST /login`.

### [CRITICAL] Insecure Password Storage (MD5 sem salt, mínimo de 4 caracteres)
- **ID:** SEC-05
- **File:** `models/user.py:29, 32`; `routes/user_routes.py:64, 115`
- **Description:** `set_password` grava `hashlib.md5(pwd.encode()).hexdigest()` e `check_password` compara com o mesmo MD5. A política aceita senhas a partir de 4 caracteres (`len(password) < 4`) no cadastro e na atualização.
- **Impact:** Um vazamento do banco (ou da API, ver SEC-04) entrega as senhas: MD5 sem salt é calculado em bilhões por segundo e senhas iguais têm hashes iguais.
- **Recommendation:** Usar `werkzeug.security.generate_password_hash`/`check_password_hash` (scrypt/pbkdf2 com salt) e mínimo de 8 caracteres para senhas novas. Para não trancar quem já está no banco, `check_password` aceita o hash MD5 legado uma última vez e regrava com o algoritmo novo no login bem-sucedido. (Playbook: hash de senha com algoritmo adaptativo)
- **Contract:** senhas novas com menos de 8 caracteres passam a ser recusadas (400); os hashes MD5 existentes são migrados no próximo login.

### [HIGH] Business Logic in the Wrong Layer (rotas fazem consulta, regra e serialização; services/ e utils/ ignorados)
- **ID:** ARC-02
- **File:** `routes/task_routes.py:14-59, 92-144, 166-215, 247-266, 275-297`; `routes/user_routes.py:12-24, 54-78, 102-125, 140-142, 159-181`; `routes/report_routes.py:15-99, 109-153, 159-164, 173-180`; `models/task.py:38-60`; `services/notification_service.py:4-48`; `utils/helpers.py:57-108`
- **Description:** Os blueprints leem o request, consultam o banco (`Task.query`, `db.session.add/commit/delete`), aplicam as regras de domínio (status e prioridade válidos, cálculo de atraso, taxa de conclusão, relatórios de produtividade, remoção em cascata das tasks do usuário à mão em `user_routes.py:140-142`) e montam a resposta. Não existe camada de controllers nem de services em uso: os métodos de domínio do model (`Task.validate_status`, `validate_priority`, `is_overdue`), a validação pronta de `utils/helpers.process_task_data` e o `NotificationService` existem e ninguém os chama, enquanto as rotas reimplementam a mesma regra.
- **Impact:** Nenhuma regra pode ser testada sem subir o Flask e um banco; mudar a definição de "atrasada" exige editar seis rotas, e as camadas `services/` e `utils/` enganam quem lê a estrutura de pastas.
- **Recommendation:** Rotas finas (Blueprint por domínio) chamando controllers; regra de domínio nos models (`Task.is_overdue`, validação de status e prioridade) e em services (relatórios, criação e atualização de tasks e usuários); acesso a dados concentrado nos models/repositórios. (Playbook: extrair controller e service)

### [HIGH] Tight Coupling without Dependency Injection (NotificationService)
- **ID:** ARC-04
- **File:** `services/notification_service.py:5-10, 15-20`
- **Description:** `NotificationService` fixa host, porta e credenciais do SMTP no construtor e cria `smtplib.SMTP(self.email_host, self.email_port)` dentro de `send_email`, de forma síncrona e sem timeout. Também guarda as notificações numa lista da instância (`self.notifications = []`, linha 6) como se fosse persistência. Hoje o serviço não é instanciado em lugar nenhum (ver QLT-06).
- **Impact:** Não há como testar o envio sem um servidor SMTP real nem trocar o provedor; se o serviço for ligado às rotas como está, cada request que notifica fica bloqueado pela conexão SMTP e as notificações somem a cada reinício.
- **Recommendation:** Receber a configuração SMTP (do módulo `config`) e um cliente de email injetado pelo composition root, atrás de uma interface (`EmailSender`), com timeout. (Playbook: injeção de dependência pelo composition root)

### [MEDIUM] Insecure Runtime Configuration (debug e 0.0.0.0 fixos)
- **ID:** SEC-07
- **File:** `app.py:15, 34`
- **Description:** O comando de start roda `app.run(debug=True, host='0.0.0.0', port=5000)`: o debugger interativo do Werkzeug fica ativo e a aplicação escuta em todas as interfaces, sem leitura do ambiente. `CORS(app)` libera todas as origens (sem credenciais).
- **Impact:** Qualquer máquina da rede alcança a API e o console do debugger (protegido só pelo PIN); tracebacks com código e variáveis aparecem a cada erro.
- **Recommendation:** Ler `FLASK_DEBUG`, `HOST` e `PORT` do ambiente, com padrão seguro (`debug` desligado, `127.0.0.1`), mantendo a porta 5000; origens de CORS configuráveis. (Playbook: configuração via variáveis de ambiente)
- **Contract:** a aplicação passa a escutar em `127.0.0.1` por padrão (antes `0.0.0.0`); `HOST=0.0.0.0` restaura o acesso pela rede.

### [MEDIUM] N+1 Query
- **ID:** PRF-01
- **File:** `routes/task_routes.py:41-57`; `routes/user_routes.py:22`; `routes/report_routes.py:55-56, 161-163`
- **Description:** `GET /tasks` executa `User.query.get` e `Category.query.get` para cada task; `GET /users` faz `len(u.tasks)` (carga lazy) por usuário; `/reports/summary` consulta as tasks de cada usuário dentro do laço; `GET /categories` faz um `COUNT` por categoria.
- **Impact:** Com 1.000 tasks, `GET /tasks` dispara até 2.001 queries; o tempo de resposta cresce linearmente com os dados.
- **Recommendation:** Eager loading (`joinedload(Task.user)`, `joinedload(Task.category)`) e contagens agrupadas (`GROUP BY user_id`, `GROUP BY category_id`) numa única query. (Playbook: N+1 para JOIN ou eager loading)

### [MEDIUM] Unbounded Query / In-Memory Aggregation
- **ID:** PRF-02
- **File:** `routes/task_routes.py:14, 281-287`; `routes/user_routes.py:12`; `routes/report_routes.py:30-43, 56-61, 109-135`
- **Description:** O cálculo de tasks atrasadas carrega a tabela inteira (`Task.query.all()`) e filtra em Python em `/tasks/stats` e `/reports/summary`; a taxa de conclusão por usuário e as estatísticas de `/reports/user/<id>` contam status num laço; `GET /tasks` e `GET /users` listam tudo sem paginação.
- **Impact:** Relatórios e estatísticas ficam mais lentos e consomem memória proporcional ao total de tasks a cada chamada.
- **Recommendation:** Contagens com `COUNT`/`GROUP BY` e filtro de atraso (`due_date < agora AND status NOT IN (...)`) no banco, mantendo o formato da resposta; paginação opcional (`?page=&per_page=`) nas listagens, sem mudar a resposta padrão. (Playbook: agregação no banco e paginação opcional)

### [MEDIUM] Decentralized Error Handling
- **ID:** ERR-01
- **File:** `app.py:20-21`; `routes/task_routes.py:13, 62-63, 146-154, 217-223, 231-238`; `routes/user_routes.py:80-90, 127-132, 144-151`; `routes/report_routes.py:182-188, 204-209, 217-223`
- **Description:** Não há `errorhandler` registrado (o ponto natural seria o entry point, depois dos blueprints). Cada handler repete o próprio `try/except` com `rollback` e mensagem própria; 404 e 500 do Flask fora dessas rotas saem em HTML.
- **Impact:** Erros iguais têm respostas diferentes, e um erro não previsto em rota sem `try` devolve a página HTML de debug em vez de JSON.
- **Recommendation:** Error handlers centrais (exceções de domínio como `NotFoundError`/`ValidationError` mapeadas para 404/400, e um handler genérico 500 que faz rollback e registra o erro), com controllers levantando exceções em vez de montar respostas de erro. (Playbook: error handler central)

### [MEDIUM] Swallowed Exceptions (except sem tipo)
- **ID:** ERR-02
- **File:** `routes/task_routes.py:62, 137, 204, 236`; `routes/user_routes.py:130, 149`; `routes/report_routes.py:186, 207, 221`; `utils/helpers.py:46, 49, 88`
- **Description:** Doze `except:` sem tipo convertem qualquer falha numa resposta genérica, sem registrar a causa. Em `GET /tasks` (linha 62) o bloco envolve a rota inteira e devolve `{'error': 'Erro interno'}`.
- **Impact:** Bugs de código (um `AttributeError`, por exemplo) viram "Erro interno" sem log, e a causa real some; o `except:` também captura `KeyboardInterrupt` e `SystemExit`.
- **Recommendation:** Capturar exceções específicas (`ValueError` no parse de data, `SQLAlchemyError` no commit) e deixar o resto subir até o handler central, que registra com logging. (Playbook: error handler central)

### [MEDIUM] Missing Input Validation
- **ID:** QLT-01
- **File:** `routes/task_routes.py:96, 113, 167, 182, 261, 264`; `routes/user_routes.py:102-103, 124-125`; `routes/report_routes.py:196-202`; `requirements.txt:4`
- **Description:** Tipos não são verificados: `priority` é comparado com inteiros sem conversão (`priority < 1`, linhas 113 e 182), `len(title)` assume string (96, 167), `int(priority)` e `int(user_id)` na busca não tratam texto (261, 264). `PUT /categories/<id>` usa `'name' in data` sem checar se o body existe (196-197). `PUT /users/<id>` aceita nome vazio e `active` de qualquer tipo. `marshmallow` está declarado e não é usado; a validação de criar e atualizar é escrita à mão e diferente em cada rota.
- **Impact:** `POST /tasks` com `"priority": "alta"` ou `GET /tasks/search?priority=abc` gera 500 (`TypeError`/`ValueError`); `PUT /categories/1` com body `null` gera 500; `PUT /users/1` com `"active": "não"` grava um valor inválido.
- **Recommendation:** Validação na borda com funções de validação (ou schemas) compartilhadas entre criar e atualizar, convertendo tipos e devolvendo 400 com a mesma mensagem de hoje. (Playbook: validação de entrada na borda)

### [MEDIUM] Duplicated Code (regra de atraso, serialização, validação)
- **ID:** QLT-02
- **File:** `routes/task_routes.py:17-28, 30-39, 71-80, 92-114, 166-184, 284-287`; `routes/user_routes.py:61, 106, 162-180`; `routes/report_routes.py:34-36, 132-135`; `models/task.py:39, 50-60`; `utils/helpers.py:21, 57-108`
- **Description:** A regra "vencida e não concluída/cancelada" aparece em seis rotas, enquanto `Task.is_overdue()` já existe. `GET /tasks` e `GET /users/<id>/tasks` montam à mão o mesmo dicionário de `Task.to_dict()`. A validação de task é escrita duas vezes nas rotas (criar e atualizar) e uma terceira em `process_task_data`; a regex de email e a lista de status estão copiadas em três lugares.
- **Impact:** Uma mudança de regra (por exemplo, considerar `due_date` no fim do dia) precisa ser repetida em seis lugares, e as cópias já divergem (a busca de `utils` aceita `dd/mm/aaaa`, as rotas não).
- **Recommendation:** Usar `Task.is_overdue()` e `Task.to_dict()` em todos os pontos, com um único validador de task e constantes de domínio num só módulo. (Playbook: consolidar duplicação em função ou método do model)

### [MEDIUM] Deprecated API: datetime.utcnow()
- **ID:** DEP-01
- **File:** `models/category.py:11`; `models/task.py:15, 16, 52`; `routes/report_routes.py:35, 42, 45, 71, 133`; `routes/task_routes.py:31, 72, 215, 285`; `routes/user_routes.py:172`; `seed.py:66, 67, 69, 70, 74`; `services/notification_service.py:35`; `utils/helpers.py:38`
- **Description:** `datetime.utcnow()` é deprecated desde o Python 3.12; a versão não é declarada no projeto e o ambiente local é 3.13.7, onde a chamada emite `DeprecationWarning`. Inclui os `default=datetime.utcnow` das colunas.
- **Impact:** Avisos em tempo de execução hoje e quebra quando a função for removida; datetimes ingênuos misturados com conscientes geram `TypeError` em comparações.
- **Recommendation:** Um helper `utcnow()` que devolve `datetime.now(timezone.utc).replace(tzinfo=None)`, usado nos defaults (`default=utcnow`) e nas comparações, mantendo o formato ingênuo em UTC que o SQLite já guarda. (Playbook: substituir API deprecated)

### [MEDIUM] Deprecated API: Model.query.get()
- **ID:** DEP-01
- **File:** `routes/report_routes.py:105, 192, 213`; `routes/task_routes.py:42, 51, 67, 117, 122, 158, 188, 195, 227`; `routes/user_routes.py:29, 94, 136, 155`
- **Description:** `Query.get()` é legado no SQLAlchemy 2.x (instalado pelo Flask-SQLAlchemy 3.1.1) e emite `LegacyAPIWarning`.
- **Impact:** Aviso a cada chamada e remoção prevista numa próxima major do SQLAlchemy, que quebraria todas as rotas por id.
- **Recommendation:** `db.session.get(Model, id)`. (Playbook: substituir API deprecated)

### [LOW] Schema and Seed Coupled to Application Code (caminho do banco fixo)
- **ID:** ARC-07
- **File:** `app.py:11`
- **Description:** A URI `sqlite:///tasks.db` está fixa no entry point (o Flask-SQLAlchemy 3.x a resolve para `instance/tasks.db`). O `db.create_all()` no entry point (linhas 30-31) e o seed em script separado são aceitáveis.
- **Impact:** Não dá para apontar testes ou outro ambiente para outro banco sem editar o código.
- **Recommendation:** `DATABASE_URL` lida do ambiente no módulo `config`, com o mesmo padrão `sqlite:///tasks.db`; `create_all` dentro de `create_app()`. (Playbook: configuração via variáveis de ambiente)
- **Severity note:** LOW pela regra de Ajuste: só o caminho é fixo, sem schema ou seed na conexão.

### [LOW] Disorganized Routing / Middleware Misuse (categorias no blueprint de relatórios)
- **ID:** ARC-08
- **File:** `routes/report_routes.py:157, 167, 190, 211`; `routes/task_routes.py:87-90, 162-164`; `routes/user_routes.py:44-47, 98-100, 187-189`
- **Description:** O CRUD de `/categories` está registrado no blueprint `reports`. A checagem de body JSON (`if not data: return ... 400`) é repetida no início de cada handler de escrita.
- **Impact:** Quem procura a rota de categorias não a encontra pelo nome do arquivo; cada nova rota precisa lembrar de copiar a checagem.
- **Recommendation:** Um blueprint `categories` próprio e um helper único para ler o body JSON na borda. (Playbook: rotas por domínio (Blueprint / Router) com middlewares)

### [LOW] Print / Console as Logging
- **ID:** QLT-03
- **File:** `routes/task_routes.py:149, 153, 219, 234`; `routes/user_routes.py:83, 89, 147`; `services/notification_service.py:21, 24`; `utils/helpers.py:39, 41`
- **Description:** Eventos e erros são registrados com `print`, sem nível nem formato; não há `import logging` no projeto. (Os `print` do `seed.py` mostram progresso de script e não contam.)
- **Impact:** Não dá para filtrar erros por nível nem desligar o ruído em produção; erros de commit somem no stdout.
- **Recommendation:** `logging` configurado no composition root e `logger = logging.getLogger(__name__)` nos módulos. (Playbook: logging configurado no composition root)

### [LOW] Magic Numbers and Strings
- **ID:** QLT-04
- **File:** `routes/task_routes.py:96, 99, 110, 113, 167, 169, 177, 182`; `routes/user_routes.py:64, 71, 115, 120`; `routes/report_routes.py:45, 129`; `models/task.py:39, 46`; `utils/helpers.py:110-116`
- **Description:** Limites de título (3 e 200), faixa de prioridade (1 a 5), lista de status, lista de papéis, mínimo de senha, janela de 7 dias e "alta prioridade é `<= 2`" estão soltos na lógica, enquanto `utils/helpers.py` define `VALID_STATUSES`, `VALID_ROLES`, `MAX_TITLE_LENGTH` e outras constantes que ninguém importa.
- **Impact:** Mudar uma regra (um novo status, por exemplo) exige caçar literais em vários arquivos.
- **Recommendation:** Constantes de domínio num módulo único, importadas por models, validadores e services. (Playbook: constantes nomeadas)

### [LOW] Poor Naming
- **ID:** QLT-05
- **File:** `routes/report_routes.py:24-28`; `models/category.py:14`; `models/user.py:27, 31`; `models/task.py:45`
- **Description:** Contadores `p1` a `p5` para as prioridades, dicionário `d` em `Category.to_dict`, parâmetros `pwd` e `p`.
- **Impact:** O leitor precisa decodificar que `p1` é "critical" olhando o dicionário da resposta.
- **Recommendation:** Nomes descritivos nas variáveis internas (`by_priority`, `password`, `priority`), sem mudar os campos da resposta. (Playbook: limpeza de legibilidade)

### [LOW] Dead Code and Unused Imports
- **ID:** QLT-06
- **File:** `app.py:7`; `models/task.py:3, 38-48`; `models/user.py:34-38`; `routes/task_routes.py:7`; `routes/user_routes.py:6`; `routes/report_routes.py:7, 8`; `services/notification_service.py:1-48`; `utils/helpers.py:3-7, 9-108, 110-116`; `requirements.txt:4, 5, 6`
- **Description:** Imports não usados: `os, sys, json, datetime` só tem `datetime` usado em `app.py:7`; `json` em `models/task.py:3`; `json, os, sys, time` em `task_routes.py:7`; `hashlib, json` em `user_routes.py:6`; `format_date, calculate_percentage` (importados e não chamados) e `json` em `report_routes.py:7-8`; `os, json, sys, math, hashlib` em `helpers.py:3-7`. Nunca chamados: `Task.validate_status`, `Task.validate_priority`, `User.is_admin`, todo o módulo `services/notification_service.py` e todas as funções e constantes de `utils/helpers.py`. Dependências declaradas sem import: `marshmallow`, `requests`, `python-dotenv`.
- **Impact:** Quem mantém acredita que existe validação centralizada e serviço de notificação em uso, e a instalação traz pacotes inúteis.
- **Recommendation:** Remover imports e funções mortas; reaproveitar no lugar certo o que tem valor (validação, constantes, `is_overdue`, `is_admin`, `python-dotenv` para a config) e remover do manifesto o que continuar sem uso. (Playbook: limpeza de legibilidade)

### [LOW] Verbose or Inconsistent Code
- **ID:** QLT-07
- **File:** `models/task.py:40-43, 46-48, 50-60`; `models/user.py:35-38`; `utils/helpers.py:21-23, 53-55`; `routes/task_routes.py:30-39`
- **Description:** `if/else` que devolvem `True`/`False` (`is_admin`, `validate_status`, `validate_email`), ifs aninhados em três níveis para uma condição booleana (`is_overdue` e a cópia em `GET /tasks`), `type(tags) == list` em vez de `isinstance`.
- **Impact:** Código mais longo de ler e de revisar do que a regra exige.
- **Recommendation:** Expressões booleanas diretas (`return self.role == 'admin'`) e `isinstance`. (Playbook: limpeza de legibilidade)

## Catalog coverage
- **Deprecated APIs:** 2 findings (DEP-01: `datetime.utcnow()`, `Model.query.get()`), checked against Python 3.13.7 (local, versão não declarada), Flask 3.0.0 (Werkzeug 3.x), Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)
- **Checked, no occurrence:** SEC-01 (a busca usa `Task.title.like(f'%{query}%')` do ORM, que vira parâmetro), SEC-06, SEC-08, ARC-01 (os blueprints concentram rota, regra e dados por domínio, mas config, schema e models já estão separados: registrado como ARC-02), ARC-03 (a lista `notifications` de `NotificationService` nunca é instanciada: citada em ARC-04), ARC-05, ARC-06 (a remoção do usuário e das suas tasks acontece num único commit, e ao apagar uma categoria o SQLAlchemy anula o `category_id` das tasks pelo backref: nenhum estado parcial confirmado)

```text
================================
Total: 22 findings
================================
```
