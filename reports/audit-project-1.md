```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask 3.1.1, sem ORM: SQL cru via sqlite3
Files:   4 analyzed | ~780 lines of code
```

## Summary
CRITICAL: 5 | HIGH: 4 | MEDIUM: 6 | LOW: 7

## Findings

### [CRITICAL] SQL Injection
- **ID:** SEC-01
- **File:** `app.py:62-69`; `models.py:28, 47-50, 57-61, 68, 92, 109-111, 126-129, 140, 148-151, 155, 157-161, 163-166, 174, 188, 192, 220, 224, 279-281, 291, 293, 295, 297`
- **Description:** Praticamente todas as queries de `models.py` são montadas por concatenação de strings com valores do request, por exemplo `"SELECT * FROM usuarios WHERE email = '" + email + "' AND senha = '" + senha + "'"` em `models.py:110` (login), os `INSERT`/`UPDATE` de produtos e usuários (`models.py:47-50, 57-61, 126-129`), a busca com `LIKE '%" + termo + "%'` (`models.py:291`) e o `UPDATE pedidos SET status` (`models.py:280`). Além disso, a rota `POST /admin/query` (`app.py:62-69`) executa com `cursor.execute(query)` o SQL recebido no campo `sql` do body.
- **Impact:** `' OR '1'='1' --` no campo `email` do `POST /login` entra como o primeiro usuário (o admin) sem senha; `?q=` na busca e os campos de texto de produto e usuário permitem ler ou alterar qualquer tabela; `POST /admin/query` executa `DROP TABLE` ou `DELETE` arbitrário diretamente.
- **Recommendation:** Trocar toda concatenação por placeholders `?` com os valores numa tupla separada, inclusive nas queries que recebem ids inteiros; na busca, passar `f"%{termo}%"` como parâmetro. Remover a rota `POST /admin/query`: não existe forma segura de executar SQL vindo do cliente. (Playbook: queries parametrizadas)
- **Contract:** `POST /admin/query` deixa de existir (passa a responder 404).

### [CRITICAL] Hardcoded Credentials (SECRET_KEY, senhas de seed)
- **ID:** SEC-02
- **File:** `app.py:7`; `controllers.py:289`; `database.py:75-79`
- **Description:** `app.config["SECRET_KEY"] = "minh****"` está escrito em `app.py:7`, e o mesmo literal é repetido em `controllers.py:289`. O seed de `database.py:75-79` cria três usuários, inclusive o `admin`, com senhas fixas e triviais escritas no código.
- **Impact:** Qualquer pessoa com acesso ao repositório conhece a chave de sessão e a senha do admin de todos os ambientes; a chave é a mesma em desenvolvimento e produção e não pode ser trocada sem alterar código.
- **Recommendation:** Ler `SECRET_KEY` do ambiente num módulo de configuração (falhando no boot se ausente fora de desenvolvimento) e remover o literal de `controllers.py`; mover o seed para um script separado que gere as senhas com hash, lendo a senha do admin de variável de ambiente. (Playbook: configuração via variáveis de ambiente)

### [CRITICAL] Missing Authentication / Authorization
- **ID:** SEC-03
- **File:** `app.py:14-16, 18, 24, 26, 28, 47-57, 59-78`; `controllers.py:24, 64, 98, 128, 229, 237, 257`; `database.py:32, 76`
- **Description:** O projeto não tem nenhum mecanismo de autenticação: zero ocorrências de `login_required`, `before_request` ou leitura do header `Authorization`, e `POST /login` (`controllers.py:167-186`) não emite token nenhum. Ficam abertas rotas destrutivas e administrativas: `POST /admin/reset-db` (`app.py:47-57`, apaga as quatro tabelas), `POST /admin/query` (`app.py:59-78`), `DELETE /produtos/<id>` (`controllers.py:98`), `POST`/`PUT /produtos` (`controllers.py:24, 64`), `PUT /pedidos/<id>/status` (`controllers.py:237`), `GET /usuarios` (`controllers.py:128`), `GET /pedidos` (`controllers.py:229`) e `GET /relatorios/vendas` (`controllers.py:257`). O papel `tipo` existe na tabela e no seed (`database.py:32, 76`), mas nunca é verificado.
- **Impact:** Uma única chamada anônima a `POST /admin/reset-db` apaga todos os dados da loja; qualquer pessoa altera preços, apaga produtos, aprova ou cancela pedidos de terceiros e baixa a lista completa de clientes e o faturamento.
- **Recommendation:** Fazer o login emitir um token assinado com a `SECRET_KEY` e criar um middleware (decorator) que valide o token e o papel; exigir `tipo == "admin"` nas rotas de gestão de produtos, usuários, pedidos, relatórios e `/admin/*`, mantendo públicos o catálogo de produtos, o cadastro, o login e `/health`. (Playbook: middleware de autenticação e autorização)
- **Contract:** As rotas listadas passam a responder 401 sem credencial e 403 para usuário que não é admin, onde antes respondiam 200/201.

### [CRITICAL] Sensitive Data Exposure (senhas, SECRET_KEY)
- **ID:** SEC-04
- **File:** `app.py:70-72`; `controllers.py:286-289`; `models.py:75-86, 92-102`
- **Description:** `get_todos_usuarios` e `get_usuario_por_id` fazem `SELECT * FROM usuarios` e serializam o campo `"senha"` (`models.py:83, 99`), que chega às respostas de `GET /usuarios` e `GET /usuarios/<id>`. O `GET /health` devolve `"secret_key"`, `"db_path"` e `"debug"` (`controllers.py:287-289`). `POST /admin/query` devolve `dict(row)` de qualquer tabela, inclusive `usuarios` (`app.py:72`).
- **Impact:** Uma chamada anônima a `GET /usuarios` entrega as senhas (em texto puro, ver SEC-05) de todos os clientes e do admin; `GET /health`, rota pública de monitoramento, entrega a chave de sessão.
- **Recommendation:** Serializar usuários com uma lista de campos permitidos (`id`, `nome`, `email`, `tipo`, `criado_em`), nunca com `SELECT *`; reduzir o `/health` a `status`, `database` e `counts`. (Playbook: serialização com lista de campos permitidos (e logs mascarados))
- **Contract:** O campo `senha` some das respostas de `/usuarios`; `secret_key`, `db_path` e `debug` somem do `/health`.

### [CRITICAL] Insecure Password Storage
- **ID:** SEC-05
- **File:** `controllers.py:155-158`; `models.py:109-111, 126-129`; `database.py:75-83`
- **Description:** A senha é gravada em texto puro no `INSERT INTO usuarios` (`models.py:126-129`) e no seed (`database.py:80-83`), e o login a compara crua no `WHERE ... AND senha = '...'` (`models.py:110`). O cadastro só verifica se a senha não está vazia (`controllers.py:157`), sem tamanho mínimo.
- **Impact:** Qualquer vazamento do `loja.db` ou da resposta de `/usuarios` expõe diretamente as senhas, que os clientes costumam reutilizar em outros serviços; uma senha de 1 caractere é aceita.
- **Recommendation:** Gravar com `generate_password_hash` e verificar com `check_password_hash` (Werkzeug, já instalado com o Flask), buscando o usuário só pelo email; exigir no mínimo 8 caracteres no cadastro; gerar as senhas do seed com o mesmo hash. (Playbook: hash de senha com algoritmo adaptativo)
- **Contract:** As senhas já gravadas em texto puro no `loja.db` existente deixam de validar no login; o banco precisa ser recriado pelo seed ou migrado (hash das senhas atuais).

### [HIGH] Business Logic in the Wrong Layer
- **ID:** ARC-02
- **File:** `app.py:49-55, 66-76`; `controllers.py:28-54, 72-90, 242, 266-274`; `models.py:133-169, 256-262`
- **Description:** As camadas existem só no nome. `models.py` mistura acesso a dados com regra de negócio de todos os domínios: `criar_pedido` (`models.py:133-169`) valida estoque, calcula o total e grava em três tabelas, e `relatorio_vendas` aplica faixas de desconto (`models.py:256-262`). Os controllers executam SQL direto (`health_check`, `controllers.py:266-274`) e carregam as regras de domínio (categorias válidas, limites de nome e preço, status permitidos em `controllers.py:28-54, 72-90, 242`). As rotas de `/admin` em `app.py` abrem cursor e executam SQL dentro do handler (`app.py:49-55, 66-76`).
- **Impact:** Regras de pedido e de desconto não podem ser testadas sem banco; a mesma regra precisa ser replicada a cada nova rota (como já ocorre entre criar e atualizar produto), e qualquer troca de banco exige mexer em controllers e no entry point.
- **Recommendation:** Separar em models (acesso a dados por entidade, só queries), services (regra de pedido, estoque, desconto, validações de domínio) e controllers (ler entrada, chamar service, montar resposta); tirar todo SQL de `app.py` e `controllers.py`. (Playbook: extrair controller e service; extrair model)

### [HIGH] Global Mutable State (conexão SQLite compartilhada)
- **ID:** ARC-03
- **File:** `database.py:4, 7-11`
- **Description:** `db_connection = None` é uma variável de módulo atribuída via `global db_connection` na primeira chamada de `get_db()` e depois compartilhada por todos os requests, aberta com `check_same_thread=False` (`database.py:10`). Todas as funções de `models.py`, `controllers.health_check` e as rotas de `/admin` usam essa mesma conexão.
- **Impact:** O servidor do Flask atende requests em threads; dois pedidos simultâneos compartilham a mesma transação, e o `commit()` de um grava as escritas pela metade do outro (ver ARC-06). Testes não conseguem isolar o banco por execução.
- **Recommendation:** Abrir uma conexão por request (guardada em `flask.g` e fechada em `teardown_appcontext`) a partir de uma factory configurada no composition root, com o caminho do banco vindo da configuração. (Playbook: remover estado global com injeção de dependência)

### [HIGH] Tight Coupling without Dependency Injection
- **ID:** ARC-04
- **File:** `app.py:4, 49, 66`; `controllers.py:3, 208-210, 247-250, 266`; `models.py:1, 5, 25, 44, 55, 66, 73, 90, 106, 123, 134, 172, 204, 236, 276, 286`; `database.py:5, 10`
- **Description:** Cada função de `models.py`, `controllers.health_check` e as rotas de `/admin` chamam `get_db()` importado diretamente de `database`, que abre `sqlite3.connect` com o caminho fixo `"loja.db"` (`database.py:5, 10`). As notificações de pedido (email, SMS, push) estão escritas como `print` dentro do controller (`controllers.py:208-210, 247-250`), sem nenhuma interface que permita plugar um envio real.
- **Impact:** Não há como rodar a aplicação ou um teste contra outro banco sem editar código; implementar o envio real de email exigiria colocar I/O externo bloqueante dentro do handler de criação de pedido.
- **Recommendation:** Criar a conexão (ou a factory) no composition root e passá-la às camadas de dados; isolar as notificações num serviço `Notifier` com implementação de log injetada, chamado pelo service de pedidos. (Playbook: injeção de dependência pelo composition root; isolar integração externa atrás de uma interface)

### [HIGH] Missing Transaction / Referential Integrity
- **ID:** ARC-06
- **File:** `controllers.py:245-250`; `models.py:65-70, 139-169`; `database.py:36-53`
- **Description:** `criar_pedido` (`models.py:139-169`) verifica o estoque num laço (`models.py:144`) e só depois insere o pedido, os itens e baixa o estoque em outro laço (`models.py:148-166`), com um único `commit()` no fim e nenhum `rollback`. `deletar_produto` (`models.py:65-70`) apaga produtos referenciados por `itens_pedido`, e o DDL não tem `FOREIGN KEY` nem `PRAGMA foreign_keys` (`database.py:36-53`). Ao cancelar um pedido, o controller anuncia "Devolver estoque" (`controllers.py:249-250`), mas nada devolve o estoque.
- **Impact:** Se um `INSERT` de item falhar no meio, as escritas pendentes ficam na conexão compartilhada e são gravadas pelo próximo `commit()` de outro request: pedido sem itens ou estoque baixado sem pedido. Dois pedidos simultâneos passam pela mesma checagem e deixam o estoque negativo. Pedidos com produto apagado passam a mostrar "Desconhecido"; pedidos cancelados prendem o estoque para sempre.
- **Recommendation:** Envolver a criação do pedido numa transação explícita com rollback em erro e baixar o estoque com `UPDATE ... SET estoque = estoque - ? WHERE id = ? AND estoque >= ?`, conferindo `rowcount`; declarar `FOREIGN KEY` com `PRAGMA foreign_keys = ON` e impedir a exclusão de produto com pedidos (ou fazer exclusão lógica pelo campo `ativo`); devolver o estoque na mesma transação ao cancelar. (Playbook: transação explícita e integridade referencial)

### [MEDIUM] Insecure Runtime Configuration
- **ID:** SEC-07
- **File:** `app.py:8, 88`
- **Description:** `app.config["DEBUG"] = True` (`app.py:8`) e `app.run(host="0.0.0.0", port=5000, debug=True)` (`app.py:88`) estão fixos no código, no comando de start do projeto.
- **Impact:** O debugger interativo do Werkzeug fica acessível a qualquer máquina da rede (protegido só pelo PIN), e as páginas de erro mostram stack traces e código-fonte.
- **Recommendation:** Ler `DEBUG` e `HOST` do ambiente, com `debug` desligado e host `127.0.0.1` por padrão, mantendo a porta 5000. (Playbook: configuração via variáveis de ambiente)

### [MEDIUM] Schema and Seed Coupled to Application Code
- **ID:** ARC-07
- **File:** `app.py:82`; `database.py:5, 14-53, 56-84`
- **Description:** A função que entrega a conexão, `get_db()`, também cria as quatro tabelas (`database.py:14-53`) e insere o seed de produtos e usuários quando a tabela de produtos está vazia (`database.py:56-84`); o caminho do banco é fixo em `db_path = "loja.db"` (`database.py:5`), relativo ao diretório de onde o processo é iniciado.
- **Impact:** Qualquer primeira chamada a `get_db()` pode criar schema e dados de demonstração, inclusive em produção; rodar o projeto a partir de outra pasta cria um banco novo vazio sem aviso.
- **Recommendation:** Mover schema e seed para um módulo de banco próprio (`init_db()` chamado pelo composition root e seed em script separado) e ler o caminho do banco da configuração, com padrão relativo à pasta do projeto. (Playbook: configuração via variáveis de ambiente; extrair model (schema e seed num módulo de banco próprio))

### [MEDIUM] N+1 Query
- **ID:** PRF-01
- **File:** `models.py:139-140, 154-155, 171-201, 203-233`
- **Description:** `get_todos_pedidos` e `get_pedidos_usuario` buscam os pedidos e, para cada pedido, fazem uma query de itens (`models.py:188, 220`) e, para cada item, outra query do nome do produto (`models.py:192, 224`). `criar_pedido` consulta o mesmo produto duas vezes por item (`models.py:140, 155`).
- **Impact:** `GET /pedidos` com 1.000 pedidos de 3 itens executa cerca de 4.000 queries; o tempo de resposta cresce linearmente com o histórico de vendas.
- **Recommendation:** Buscar pedidos, itens e nomes com um `JOIN` (`itens_pedido JOIN produtos`) filtrado pelos ids da página e agrupar em Python; em `criar_pedido`, reaproveitar os produtos lidos na validação. (Playbook: N+1 para JOIN ou eager loading)

### [MEDIUM] Decentralized Error Handling
- **ID:** ERR-01
- **File:** `app.py:77-78`; `controllers.py:10-12, 21-22, 60-62, 95-96, 108-109, 125-126, 133-134, 143-144, 164-165, 185-186, 218-220, 226-227, 234-235, 254-255, 261-262, 291-292`
- **Description:** Cada um dos 16 handlers de `controllers.py` e o `executar_query` de `app.py` repetem `except Exception as e: return jsonify({"erro": str(e)}), 500`; não há nenhum `errorhandler`/`register_error_handler` no projeto.
- **Impact:** A mensagem interna da exceção (nome de tabela, trecho do SQL, erro de tipo) chega ao cliente e ajuda a explorar a SQL Injection; erros de entrada do cliente viram 500 e não 400.
- **Recommendation:** Criar exceções de domínio (`NotFound`, `ValidationError`) lançadas pelos services e um error handler central que as traduza em 400/404 e devolva mensagem genérica com log do detalhe em erros inesperados; remover os `try/except` dos handlers. (Playbook: error handler central)

### [MEDIUM] Missing Input Validation
- **ID:** QLT-01
- **File:** `controllers.py:26-50, 66-90, 118-121, 169-170, 195-201, 239-245`; `models.py:139-146, 163-166`
- **Description:** Os tipos não são checados: `preco` como texto chega a `preco < 0` (`controllers.py:43, 87`) e lança `TypeError`; `float(preco_min)` (`controllers.py:119, 121`) lança `ValueError`. `login` e `atualizar_status_pedido` chamam `dados.get` sem checar body ausente (`controllers.py:169-170, 239-240`). A atualização de produto não valida tamanho do nome nem categoria, ao contrário da criação (`controllers.py:72-90`). Os itens do pedido não são validados (`controllers.py:195-201`): falta de `produto_id`/`quantidade` gera `KeyError` em `models.py:140`, e quantidade negativa passa pela checagem de estoque (`models.py:144`). `PUT /pedidos/<id>/status` responde 200 para pedido inexistente (`controllers.py:245`).
- **Impact:** Entradas comuns de cliente viram 500; um pedido com `"quantidade": -10` grava total negativo e aumenta o estoque (`models.py:163-166`); produtos podem ser atualizados com categoria inválida.
- **Recommendation:** Validar presença, tipo e faixa na borda com uma função de validação por recurso, compartilhada entre criar e atualizar, exigindo `quantidade` inteira positiva e `produto_id` inteiro; responder 400 com mensagem clara e 404 para pedido inexistente. (Playbook: validação de entrada na borda)

### [MEDIUM] Duplicated Code
- **ID:** QLT-02
- **File:** `controllers.py:28-50, 72-90`; `models.py:12-21, 31-40, 79-86, 95-102, 171-201, 203-233, 304-313`
- **Description:** O dicionário de produto é montado à mão três vezes (`models.py:12-21, 31-40, 304-313`) e o de usuário duas (`models.py:79-86, 95-102`); `get_pedidos_usuario` e `get_todos_pedidos` são quase idênticas, 30 linhas cada, diferindo só no `WHERE` (`models.py:171-201, 203-233`); a validação de produto está copiada entre criar e atualizar (`controllers.py:28-50, 72-90`) e as cópias já divergiram.
- **Impact:** Uma mudança de campo precisa ser feita em vários lugares, e as cópias já divergem (a atualização não valida categoria nem tamanho do nome).
- **Recommendation:** Uma função de serialização por entidade (`produto_to_dict`, `usuario_to_dict`), uma única consulta de pedidos com filtro opcional por usuário e uma validação de produto compartilhada. (Playbook: consolidar duplicação em função ou método do model)

### [LOW] Disorganized Routing / Middleware Misuse
- **ID:** ARC-08
- **File:** `app.py:11-30, 32-78`
- **Description:** As 16 rotas de negócio são registradas uma a uma com `add_url_rule` no entry point (`app.py:11-30`), e outras três rotas (`/`, `/admin/reset-db`, `/admin/query`) são definidas com lógica no próprio `app.py` (`app.py:32-78`), fora de qualquer módulo de domínio.
- **Impact:** Para achar ou acrescentar uma rota é preciso editar o entry point; não há onde aplicar autenticação ou prefixo por grupo de rotas.
- **Recommendation:** Um Blueprint por domínio (produtos, usuários, pedidos, relatórios, admin) registrado no composition root. (Playbook: rotas por domínio (Blueprint / Router) com middlewares)

### [LOW] Unbounded Query / In-Memory Aggregation
- **ID:** PRF-02
- **File:** `models.py:7, 75, 206, 299`
- **Description:** `GET /produtos`, `GET /usuarios`, `GET /pedidos` e `GET /produtos/busca` devolvem a tabela inteira com `fetchall()`, sem `LIMIT` nem paginação. As agregações do relatório já são feitas no banco (`COUNT`, `SUM`).
- **Impact:** As listagens de pedidos e usuários crescem sem limite com o uso, aumentando memória e tempo de resposta.
- **Recommendation:** Paginação opcional (`?page=&per_page=`) mantendo a resposta padrão sem os parâmetros. (Playbook: agregação no banco e paginação opcional)
- **Severity note:** Ajuste do catálogo aplicado: LOW, porque é só listagem sem paginação, com as agregações já feitas no banco.

### [LOW] Print / Console as Logging
- **ID:** QLT-03
- **File:** `app.py:56, 83-86`; `controllers.py:8, 11, 57, 61, 106, 161, 179, 182, 208-210, 219, 248, 250`
- **Description:** Todo registro de evento é feito com `print`, sem `logging` configurado em nenhum lugar do projeto; `controllers.py:161, 179, 182` imprimem o email do usuário em cadastro e login.
- **Impact:** Sem nível, data nem formato, não há como filtrar erros em produção; emails de clientes vão para a saída padrão sem controle.
- **Recommendation:** Configurar `logging` no composition root e usar `logger.info`/`logger.exception` por módulo, sem email completo nos logs. (Playbook: logging configurado no composition root)

### [LOW] Magic Numbers and Strings
- **ID:** QLT-04
- **File:** `controllers.py:47, 49, 52, 242`; `models.py:122, 150, 247, 250, 253, 257-262`
- **Description:** As faixas de desconto (`10000`, `5000`, `1000` e `0.1`, `0.05`, `0.02` em `models.py:257-262`), os limites de nome (`2`, `200` em `controllers.py:47, 49`), a lista de categorias (`controllers.py:52`), a lista de status (`controllers.py:242`) e os literais `'pendente'`, `'aprovado'`, `'cancelado'`, `"cliente"` (`models.py:122, 150, 247, 250, 253`) estão soltos no código.
- **Impact:** Mudar uma faixa de desconto ou acrescentar um status exige caçar literais em arquivos diferentes, com risco de esquecer um.
- **Recommendation:** Constantes nomeadas num módulo de domínio (`STATUS_PEDIDO`, `CATEGORIAS_VALIDAS`, `FAIXAS_DESCONTO`). (Playbook: constantes nomeadas)

### [LOW] Poor Naming
- **ID:** QLT-05
- **File:** `controllers.py:14, 56, 64, 98, 136, 160`; `models.py:24, 54, 65, 89, 187, 191, 219, 223`
- **Description:** Parâmetros e variáveis chamados `id` fazem sombra ao built-in (`controllers.py:14, 56, 64, 98, 136, 160`; `models.py:24, 54, 65, 89`); `cursor2` e `cursor3` (`models.py:187, 191, 219, 223`) não dizem o que consultam.
- **Impact:** Leitura mais difícil e risco de usar o `id` errado em funções maiores.
- **Recommendation:** Renomear para `produto_id`, `usuario_id`, `itens_cursor` etc., sem mudar os nomes de rota nem de campos da API. (Playbook: limpeza de legibilidade)

### [LOW] Dead Code and Unused Imports
- **ID:** QLT-06
- **File:** `models.py:2`; `database.py:2`
- **Description:** `import sqlite3` em `models.py:2` e `import os` em `database.py:2` nunca são usados nos respectivos arquivos.
- **Impact:** Ruído na leitura e falsa impressão de dependência entre módulos.
- **Recommendation:** Remover os imports. (Playbook: limpeza de legibilidade (remover código morto))

### [LOW] Verbose or Inconsistent Code
- **ID:** QLT-07
- **File:** `controllers.py:200, 268`; `models.py:7, 28, 63, 70, 75, 92, 110, 140, 174, 188, 206, 220, 283, 289`
- **Description:** `SELECT *` em todas as leituras (`models.py:7, 28, 75, 92, 110, 140, 174, 188, 206, 220, 289`); `cursor.execute("SELECT 1")` sem uso no health (`controllers.py:268`); `if not itens or len(itens) == 0` redundante (`controllers.py:200`); `return True` que nenhum chamador lê (`models.py:63, 70, 283`).
- **Impact:** Código mais longo do que precisa; o `SELECT *` leva colunas novas (como a senha, ver SEC-04) para a resposta sem que ninguém decida isso.
- **Recommendation:** Listar as colunas em cada `SELECT` e remover as linhas sem efeito. (Playbook: limpeza de legibilidade)

## Catalog coverage
- **Deprecated APIs:** none found, checked against Python 3.13.7 (local, versão não declarada no projeto), Flask 3.1.1 (Werkzeug 3.x), flask-cors 5.0.1
- **Checked, no occurrence:** SEC-06, SEC-08, ARC-01, ARC-05, ERR-02

```text
================================
Total: 22 findings
================================
```
