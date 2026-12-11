```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: task-manager-api
Stack:   Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)
Files:   37 analyzed (7 empty __init__.py) | ~1314 lines of code
```

## Summary
CRITICAL: 1 | HIGH: 0 | MEDIUM: 1 | LOW: 1

## Findings

### [CRITICAL] Hardcoded Credentials (senhas do seed)
- **ID:** SEC-02
- **File:** `seed.py:21, 28, 35`
- **Description:** O script de seed separado grava senhas literais curtas para os três usuários com `set_password('****')`, inclusive para `joao@email.com`, que recebe o papel `admin` (`seed.py:22`). O resto da configuração já vem do ambiente por `src/config/settings.py`, mas o seed não passa por ele para a senha, e nem o `.env.example` nem o README citam uma variável para ela.
- **Impact:** Quem lê o repositório entra como admin em qualquer banco populado pelo seed e, com o token emitido no login, apaga usuários, tasks e categorias e lê os relatórios protegidos; a senha é a mesma em todas as instalações.
- **Recommendation:** Ler a senha dos usuários do seed de `SEED_PASSWORD` pelo `Settings`; sem a variável, gerar uma senha aleatória por usuário, sem registrar o valor, e avisar no log. Os registros inseridos e apagados pelo seed continuam os mesmos. Documentar `SEED_PASSWORD` no `.env.example` e no README. (Playbook: configuração via variáveis de ambiente)
- **Contract:** os usuários do seed deixam de entrar com as senhas fixas antigas; a credencial de desenvolvimento passa a ser o valor de `SEED_PASSWORD` definido antes de rodar `python seed.py`.

### [MEDIUM] Missing Input Validation (campos de texto sem checagem de tipo)
- **ID:** QLT-01
- **File:** `src/controllers/category_controller.py:25-31, 42-45`; `src/controllers/task_controller.py:49-52, 76, 95-96`; `src/controllers/user_controller.py:54-55, 67`
- **Description:** Parte dos campos de texto é gravada sem checar o tipo: `name`, `description` e `color` em `POST /categories` (só a presença de `name` é conferida) e `description` e `color` em `PUT /categories/<id>`; `description` em `POST /tasks` e `PUT /tasks/<id>`; `name` em `POST /users`. `_validate_tags` aceita qualquer lista, e `Task.set_tags` faz `",".join(tags)` (`src/models/task.py:55`), que falha com elementos que não são texto. O `title` das tasks e o `name` do `PUT /users/<id>` já são validados, então a regra muda de campo para campo.
- **Impact:** Um body como `{"name": ["x"]}` em `POST /categories` ou `{"tags": [1, 2]}` em `POST /tasks` chega ao SQLite ou ao `join` e vira `ProgrammingError`/`TypeError`, respondido como 500 `Erro interno` em vez de 400; números e booleanos passam e ficam gravados em colunas de texto.
- **Recommendation:** Validar na borda, nos controllers, que `name`, `description`, `color` e cada tag sejam texto (aceitando `null` onde a coluna é opcional), com um helper em `src/validators.py` usado igualmente na criação e na atualização, respondendo 400 no formato `{"error": ...}`. (Playbook: validação de entrada na borda)

### [LOW] Unbounded Query / In-Memory Aggregation (listas de tasks sem paginação)
- **ID:** PRF-02
- **File:** `src/controllers/task_controller.py:118-125`; `src/controllers/user_controller.py:49, 105`; `src/models/task.py:115-117, 119-131`
- **Description:** `GET /tasks/search` devolve todas as tasks que casam com o filtro (com `q` vazio, a tabela inteira), e `GET /users/<id>` e `GET /users/<id>/tasks` devolvem todas as tasks do usuário via `Task.list_by_user`. `GET /tasks` e `GET /users` já aceitam `?page=&per_page=`, e as agregações dos relatórios já estão no banco.
- **Impact:** A resposta dessas rotas cresce sem limite com a tabela de tasks, que cresce com o uso; uma busca sem filtro carrega e serializa todas as tasks num request.
- **Recommendation:** Aplicar a mesma paginação opcional de `GET /tasks` (`parse_pagination` com `limit`/`offset` em `Task.search` e `Task.list_by_user`) em `GET /tasks/search` e `GET /users/<id>/tasks`, mantendo a lista completa quando `?page` não é enviado. (Playbook: agregação no banco e paginação opcional)
- **Severity note:** LOW pela regra de Ajuste do PRF-02: é só listagem sem paginação, com as agregações já feitas no banco.

## Catalog coverage
- **Deprecated APIs:** none found, checked against Python 3.13.7 (local), Flask 3.0.0, Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)
- **Checked, no occurrence:** SEC-01, SEC-03, SEC-04, SEC-05, SEC-06, SEC-07, SEC-08, ARC-01, ARC-02, ARC-03, ARC-04, ARC-05, ARC-06, ARC-07, ARC-08, PRF-01, ERR-01, ERR-02, QLT-02, QLT-03, QLT-04, QLT-05, QLT-06, QLT-07

```text
================================
Total: 3 findings
================================
```
