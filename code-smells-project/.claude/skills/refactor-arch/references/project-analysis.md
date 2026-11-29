# Análise de projeto (Fase 1)

Heurísticas para descobrir a stack e mapear a arquitetura de um projeto backend sem conhecê-lo de antemão. A Fase 1 é **somente leitura**: não instale dependências, não suba a aplicação e não rode seed. Comandos que apenas leem (`git ls-files`, `wc`, `grep`, `python --version`, `npm ls`) são permitidos.

A fase entrega três artefatos, e as fases seguintes dependem de todos:

| Artefato | Quem usa | Para quê |
|---|---|---|
| Ficha da stack (linguagem, framework, versões, banco, domínio) | Fase 2 | julgar APIs deprecated contra a versão certa e escrever o cabeçalho do relatório |
| Mapa da arquitetura (arquivo → responsabilidades reais) | Fases 2 e 3 | achar God Class e camadas misturadas; decidir entre criar camadas ou reorganizar as existentes |
| Inventário de endpoints e roteiro de boot | Fase 3 | linha de base e validação: cada rota é chamada antes e depois da refatoração |

## 1. Ordem de leitura

Vá do mais barato ao mais caro, e só abra um arquivo inteiro quando os passos anteriores não responderem:

1. Liste a raiz, incluindo arquivos ocultos: manifestos, lockfiles, `README*`, `Dockerfile`, `Procfile`, `.env.example`, arquivos de requisição (`*.http`, coleções Postman, `openapi.*`).
2. Leia os manifestos de dependência: linguagem, framework e versões saem daqui.
3. Leia o entry point inteiro: ele mostra como a aplicação é montada, quais módulos registram rotas e onde fica a configuração.
4. Use `grep` para rotas, tabelas e configuração (comandos prontos nas seções 5 e 8) em vez de abrir arquivo por arquivo.
5. Para o mapa da arquitetura, leia os arquivos que o `grep` apontou. Se o projeto cabe na varredura direta da Fase 2 (até cerca de 4.000 linhas, ver SKILL.md), leia todos já aqui: a Fase 2 aproveita a leitura e não reabre o que está no contexto.

O README e o nome do pacote são pistas, não provas. Quando divergem do código, vale o código, e a divergência é anotada. Em monorepo, analise só a aplicação do diretório atual e cite as vizinhas apenas se forem dependências dela.

## 2. Arquivos-fonte: o que conta

O número em `Source files` precisa bater com a realidade, porque é a primeira coisa que a pessoa confere no relatório.

| Conta | Não conta |
|---|---|
| Código da aplicação na(s) linguagem(ns) do projeto, inclusive `__init__.py` vazios, scripts de seed e migrations escritas à mão | dependências instaladas (`node_modules/`, `.venv/`, `venv/`, `vendor/`) |
| Arquivos de teste (informe à parte: `12 files + 3 test files`) | caches e builds (`__pycache__/`, `dist/`, `build/`, `coverage/`, `target/`) |
| | `.claude/`, `instance/`, bancos (`*.db`, `*.sqlite`), lockfiles |
| | manifestos, `README`, `.http`, `.json` de dados, `.env` |

Comando para listar e contar (Bash; funciona dentro ou fora de um repositório git e com espaços no caminho):

```bash
{ git ls-files -co --exclude-standard 2>/dev/null || find . -type f; } \
  | grep -E '\.(py|js|mjs|cjs|ts|tsx|jsx|go|java|kt|rb|php|cs|rs)$' \
  | grep -vE '(^|/)(node_modules|\.venv|venv|env|__pycache__|\.claude|instance|dist|build|coverage|vendor|target)/' \
  | tr '\n' '\0' | xargs -0 wc -l
```

A última linha (`total`) é o número de linhas; as demais são os arquivos. Com um único arquivo, `wc -l` não imprime `total`: a linha do arquivo já é o total. `wc -l` conta linhas em branco, por isso o bloco usa `~`.

Arquivo **vazio** é o que não tem código, só espaços, quebras de linha ou comentários (um `__init__.py` de 1 linha em branco é vazio; um que reexporta classes não é). Se houver vários, diga quantos: `15 files (3 empty __init__.py)`.

## 3. Linguagem

| Manifesto ou arquivo | Linguagem |
|---|---|
| `requirements.txt`, `pyproject.toml`, `Pipfile`, `setup.py`, `setup.cfg` | Python |
| `package.json` | JavaScript (Node.js); TypeScript se houver `tsconfig.json`, `typescript` nas dependências ou maioria de `.ts` |
| `go.mod` | Go |
| `pom.xml`, `build.gradle(.kts)` | Java ou Kotlin (pela extensão dominante) |
| `composer.json` | PHP |
| `Gemfile` | Ruby |
| `*.csproj`, `*.sln` | C# |
| `Cargo.toml` | Rust |

Confirme pela extensão dominante na lista da seção 2. Sem manifesto, a extensão decide sozinha.

**Versão da linguagem**, nesta ordem: `requires-python` (pyproject), `.python-version`, `runtime.txt`, `engines.node` (package.json), `.nvmrc`, `.tool-versions`, `FROM` do `Dockerfile`. Se nada declarar, escreva a linguagem com `versão não declarada` e, se quiser, a versão local (`python --version`, `node --version`), deixando claro que é do ambiente:

- `Python 3.11 (requires-python)`
- `Python (versão não declarada; ambiente local 3.13.7)`
- `JavaScript (Node.js, versão não declarada; ambiente local 22.14.0)`

A versão importa na Fase 2: `datetime.utcnow()`, por exemplo, só é deprecated a partir do Python 3.12. Sem versão declarada, a Fase 2 julga pela versão local e diz isso no achado, porque é nela que a aplicação vai rodar na validação.

## 4. Framework e versão

Identifique o framework pela dependência **e** pela evidência no código; uma dependência declarada que ninguém importa não é o framework.

| Dependência | Framework | Evidência no código |
|---|---|---|
| `flask` | Flask | `Flask(__name__)`, `@app.route`, `Blueprint(` |
| `fastapi` | FastAPI | `FastAPI()`, `APIRouter(`, `@app.get` |
| `django` | Django | `manage.py`, `settings.py`, `urls.py` |
| `express` | Express | `express()`, `app.listen`, `express.Router()` |
| `fastify` | Fastify | `fastify()`, `fastify.register` |
| `@nestjs/core` | NestJS | `@Controller(`, `@Module(` |
| `koa` | Koa | `new Koa()` |
| `spring-boot-starter-web` | Spring Boot | `@RestController`, `@SpringBootApplication` |
| `laravel/framework` | Laravel | `routes/api.php`, `artisan` |
| `rails` | Rails | `config/routes.rb` |
| `github.com/gin-gonic/gin` | Gin | `gin.Default()` |

**Versão exata**, da mais confiável para a menos confiável:

1. Lockfile (`package-lock.json` em `"node_modules/<pacote>": { "version": ... }`, `poetry.lock`, `Pipfile.lock`) ou pacote instalado no próprio projeto (`node_modules/<pacote>/package.json`, `pip show <pacote>` num venv dentro do projeto). Um `pip` global não conta: ele mostra o ambiente da máquina, não o do projeto.
2. Pin no manifesto (`flask==3.1.1`).
3. Faixa no manifesto (`^4.18.2`): escreva `Express 4.x (^4.18.2)`, porque a versão instalada pode ser qualquer 4.x.
4. Sem versão: `Flask (versão não fixada)`.

**Versões implícitas que mudam o julgamento da Fase 2.** Registre-as na linha do framework:

| Declarado | Implica | Consequência |
|---|---|---|
| `flask-sqlalchemy` 3.1+ | SQLAlchemy 2.x | `Model.query.get()` é API legada; o moderno é `db.session.get(Model, id)` |
| `flask` 3.x | Werkzeug 3.x | APIs removidas do Werkzeug 2 quebram o boot |
| `express` 4.x | APIs deprecated no 4.x e removidas no 5 | `req.param()`, `res.send(status)` e `app.del()` são deprecated |
| `sqlite3` (Node) | API só de callbacks | trocar callbacks por async/await exige um wrapper com Promises (`util.promisify`) |

A linha do framework diz também como o código chega ao banco:

- com ORM: `Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)`;
- sem ORM: `Flask 3.1.1, sem ORM: SQL cru via sqlite3`.

**Dependências relevantes** são os pacotes do manifesto que afetam arquitetura ou segurança: driver de banco, CORS, autenticação, validação, cliente HTTP, envio de email, carregamento de `.env`. O framework e o ORM já estão na linha Framework e não se repetem. Módulos da biblioteca padrão (`sqlite3`, `smtplib`, `hashlib` do Python) não entram: o que eles revelam vai para DB tables ou para os achados da Fase 2. Ignore utilitários triviais. Anote dois desvios, que viram achados na Fase 2:

- **declarada e não usada** (nenhum `import`/`require`): por exemplo, `python-dotenv` declarado enquanto os segredos estão escritos no código;
- **usada e não declarada**: a aplicação não sobe num ambiente limpo.

## 5. Banco de dados e tabelas

**Motor**, pelos sinais:

| Sinal | Banco |
|---|---|
| `import sqlite3`, `require('sqlite3')`, `better-sqlite3`, URI `sqlite:///`, arquivos `*.db` | SQLite |
| `psycopg2`, `asyncpg`, `pg`, URI `postgresql://` | PostgreSQL |
| `pymysql`, `mysqlclient`, `mysql2`, URI `mysql://` | MySQL |
| `pymongo`, `mongoose`, URI `mongodb://` | MongoDB |
| `redis`, `ioredis` | Redis (cache ou fila, raramente o banco principal) |

Registre também o acesso: SQL cru (cursor e strings), query builder ou ORM (SQLAlchemy, Sequelize, Prisma, TypeORM, Mongoose).

**Tabelas** vêm de uma destas fontes; procure todas, porque projetos legados costumam misturar:

```bash
grep -rniE "create table|__tablename__|\(db\.Model\)|\(Base\)|sequelize\.define|mongoose\.model|@Entity|^model " \
  --include='*.py' --include='*.js' --include='*.ts' --include='*.prisma' --include='*.sql' . \
  | grep -vE 'node_modules|\.venv|\.claude'
```

- DDL cru: o nome depois de `CREATE TABLE [IF NOT EXISTS]`.
- ORM: `__tablename__`; sem ele, o Flask-SQLAlchemy usa o nome da classe em snake_case (`TaskItem` vira `task_item`).
- Migrations: o estado final, não a primeira migration.

**Ciclo de vida dos dados.** Estas respostas definem como a Fase 3 monta a linha de base sem destruir nada:

| Pergunta | Onde olhar | Por que importa |
|---|---|---|
| Onde o schema é criado? | `get_db()`, `init_db()`, `db.create_all()`, migrations | schema criado na abertura da conexão é responsabilidade misturada (achado) |
| Os dados persistem? | caminho do arquivo ou `':memory:'` | em memória, os dados somem a cada boot e o seed do boot é o único estado inicial; a linha de base usa um processo recém-iniciado |
| Onde fica o arquivo? | caminho ou URI relativa | `sqlite3.connect("x.db")` cru é relativo ao diretório de onde o processo é iniciado; no Flask-SQLAlchemy 3.x, `sqlite:///x.db` relativo vai para `instance/x.db` |
| O banco já existe? | arquivo `.db` na pasta (tamanho e data com `ls -l`) | há dados de execuções anteriores; a Fase 1 não abre nem apaga o arquivo, só registra que existe |
| Existe seed? É automático? | inserts no boot (às vezes só quando a tabela está vazia) ou script separado (`seed.py`, `npm run seed`) | um seed separado precisa rodar antes da linha de base para as rotas terem dados |
| O seed é destrutivo? | `DELETE FROM`, `drop_all`, `Model.query.delete()`, `TRUNCATE` antes dos inserts | seed destrutivo apaga o banco existente: registre no roteiro de boot; na Fase 3 ele só roda com o banco vazio ou com confirmação da pessoa |

## 6. Domínio

Deduza o domínio pelos substantivos de **tabelas, models e caminhos de rota**, nessa ordem de confiança. Nomes de pacote (`boilerplate`, `api`), de classe (`Manager`, `Service`, `Handler`) e mensagens de boot costumam ser genéricos ou enganosos.

| Entidades encontradas | Domínio provável |
|---|---|
| produtos, pedidos, itens do pedido, carrinho, estoque | e-commerce |
| cursos, matrículas, aulas, pagamentos | LMS / plataforma de cursos, com checkout se houver pagamento |
| tarefas, projetos, categorias, prazos, responsáveis | gerenciador de tarefas |
| pacientes, consultas, profissionais, agenda | agendamento clínico |
| contas, transações, saldos | financeiro |

Escreva o domínio como `<tipo de sistema> (<entidades principais>)` e acrescente o fluxo central quando houver um: `Agendamento clínico (pacientes, profissionais, consultas)`, `Financeiro (contas, transações, extrato mensal)`. Mantenha os nomes das entidades no idioma do código. Tabelas técnicas (logs de auditoria, sessões, migrations) aparecem em DB tables, não entre as entidades do domínio.

## 7. Entry point, comando de start e porta

**Entry point**, por stack:

| Stack | Onde procurar, em ordem |
|---|---|
| Python/Flask | arquivo com `if __name__ == "__main__":` e `app.run(...)`; `create_app()` (factory); `wsgi.py`; `FLASK_APP` em `.flaskenv` ou `.env` |
| Python/FastAPI | `uvicorn.run(...)` ou o módulo citado no comando `uvicorn modulo:app` |
| Python/Django | `manage.py` (start: `python manage.py runserver`) |
| Node.js | `scripts.start` do `package.json`, depois `main`, depois `server.js`, `index.js` ou `app.js` |
| Qualquer | `Procfile`, `CMD`/`ENTRYPOINT` do `Dockerfile`, seção "Como rodar" do README |

**Comando de start**: o que a pessoa já usa. Prefira o script declarado (`npm start`) ao comando equivalente (`node src/app.js`). Em Python sem script declarado, `python <entry point>`.

**Porta**, seguindo o valor até a origem:

- `app.run(port=...)`; sem `port`, o padrão do Flask é 5000.
- `app.listen(X)`: se `X` é um identificador, siga até a definição (objeto de config em outro arquivo, `process.env.PORT || 3000`) e cite o `arquivo:linha` onde o número aparece.
- Padrões: Flask 5000, FastAPI/uvicorn 8000, Django 8000, Express não tem padrão (a porta sempre está no código ou no ambiente).
- Anote também o host. Sem host explícito, o Flask (`app.run()`) escuta só em `127.0.0.1` e o Node (`app.listen(porta)`) em todas as interfaces. `0.0.0.0` expõe na rede; a validação usa sempre `127.0.0.1`.

**Roteiro de boot**, para a Fase 3. Registre, além do comando:

- passos anteriores obrigatórios: instalar dependências, rodar seed, build (`tsc`), migrations;
- variáveis de ambiente lidas sem valor padrão (`os.environ["X"]`, `process.env.X` sem `||`): sem elas a aplicação não sobe;
- efeitos colaterais do boot: cria arquivo de banco, roda seed, recria tabelas.

## 8. Inventário de endpoints

Procure **todas** as formas de registrar rota do framework, não só a mais comum. Rotas registradas dentro de métodos de classe (`setupRoutes(app)`), por chamada explícita (`add_url_rule`) ou no próprio entry point, ao lado do módulo de rotas, escapam de quem procura só decorators ou só um arquivo.

Um comando cobre Flask, FastAPI, Django, Express, Koa, Fastify, NestJS e Spring (Bash, GNU grep; copie como está):

```bash
grep -rnE "(@\w+\.(route|get|post|put|patch|delete)\(|add_url_rule\(|\.(get|post|put|patch|delete|all|route)\(\s*[\"'\`]/|@(Get|Post|Put|Patch|Delete|All)\(|@(Get|Post|Put|Patch|Delete|Request)Mapping|\b(re_)?path\()" \
  --include='*.py' --include='*.js' --include='*.ts' --include='*.java' --include='*.kt' . \
  | grep -vE 'node_modules|\.venv|\.claude'
```

Com a ferramenta Grep (ripgrep), use o mesmo padrão sem os escapes do shell (`` [\"'\`] `` vira `` ["'`] ``). Copie sempre dos blocos de código: dentro de tabelas Markdown o `|` aparece como `\|` e o `grep -E` passa a procurar uma barra literal. O padrão exige caminho literal começando em `/` nas rotas do estilo Express; rotas com caminho em variável (`app.get(PATHS.users, ...)`) escapam, então leia também os arquivos que chamam `app.use(` ou `express.Router()`.

Onde o prefixo é definido, por framework:

| Framework | Prefixo |
|---|---|
| Flask | `Blueprint(..., url_prefix=)` e `register_blueprint(..., url_prefix=)` |
| FastAPI | `APIRouter(prefix=)`, `include_router(..., prefix=)` |
| Django | `include()` no `urls.py` pai (rotas em `path(` e `re_path(` dos `urls.py`) |
| Express / Koa / Fastify | `app.use('/prefixo', router)`, `register(plugin, { prefix })` |
| NestJS | `@Controller('prefixo')` |
| Spring | `@RequestMapping` na classe |

Regras de montagem:

- Caminho completo = prefixo do blueprint/router + caminho da rota.
- A coluna Handler cita a linha do decorator ou da chamada que registra a rota. Quando o registro e a função ficam em arquivos diferentes (`add_url_rule`, router que aponta para um controller), cite os dois: `controllers.py:24 (reg. app.py:14)`.
- Cada par método + caminho é um endpoint: `GET /items` e `POST /items` são dois.
- No Flask, rota sem `methods=` aceita só `GET`.
- Inclua `/` e `/health` quando existirem.
- Confira contra `README`, `*.http` e coleções: rota documentada que não existe no código, ou o contrário, é uma divergência a anotar.

Guarde o inventário nesta tabela (ela não aparece no bloco impresso, mas a Fase 3 depende dela):

| # | Método | Caminho | Handler (`arquivo:linha`) | Tipo | Entrada necessária |
|---|---|---|---|---|---|
| 1 | GET | `/items/<int:id>` | `routes/items.py:30` | leitura | id existente (seed) |
| 2 | POST | `/items` | `routes/items.py:45` | criação | body: `name`, `price` |
| 3 | POST | `/admin/reset` | `app.py:50` | destrutiva, admin | nenhuma |
| 4 | POST | `/orders` | `routes/orders.py:12` | criação | body: `user_id`, `items`; efeito: baixa estoque |

**Tipo**: um só, pelo efeito mais forte, nesta precedência: `destrutiva` > `alteração` > `criação` > `leitura`.

- `destrutiva`: apaga, reinicia ou executa comando arbitrário (`DELETE`, `reset`, `truncate`, execução de SQL recebido). Um `DELETE` com cascata também é destrutivo; anote o que mais ele apaga.
- `alteração`: muda registros existentes.
- `criação`: insere registros. Se também muda outras tabelas (baixa estoque, grava log), anote o efeito na coluna Entrada.
- `leitura`: não grava nada, inclusive `POST` que só consulta, como login ou busca.

Acrescente `admin` ao tipo quando o caminho ou o nome indicar uso administrativo (`/admin`, `report`, gestão de usuários): isso não muda a linha de base, mas marca a rota para a checagem de autenticação da Fase 2.

A linha de base da Fase 3 pula as destrutivas e chama `DELETE` só sobre registros que ela mesma criou.

**Entrada necessária**: parâmetros de caminho que exigem um registro existente e campos que o handler lê do body (`request.get_json()[...]`, `req.body.x`). Sem isso a Fase 3 não consegue montar as chamadas.

## 9. Mapa da arquitetura atual

Nome de pasta ou de arquivo não é camada: um `models.py` com regra de negócio e um `routes/` que calcula relatórios estão na camada errada. Classifique cada arquivo pelo que o código **faz**:

| Responsabilidade | Sinais no código |
|---|---|
| Roteamento / HTTP | decorators ou chamadas de rota, `request`/`req`/`res`, `jsonify`, códigos de status |
| Controle de fluxo | lê a entrada, chama regra e dados, monta a resposta |
| Regra de negócio | cálculos (totais, descontos, prazos), mudanças de status, validações de domínio, orquestração de várias tabelas |
| Acesso a dados | SQL em string, `cursor.execute`, `db.run`/`db.all`, `Model.query`, `session.add`, `commit` |
| Serialização | `to_dict`, montagem manual de dicionário ou objeto de resposta |
| Configuração | `SECRET_KEY`, URIs de banco, portas, credenciais literais, leitura de `os.environ` / `process.env` |
| Integração externa | SMTP, clientes HTTP, gateway de pagamento, sistema de arquivos |
| Bootstrapping | criação do app, registro de middlewares e rotas, `create_all`, `listen` |
| Utilitário | funções puras sem estado nem I/O |

Monte o mapa assim:

| Arquivo | Linhas | Responsabilidades encontradas | Importado por |
|---|---|---|---|
| `server.py` | 120 | bootstrapping, roteamento, configuração, acesso a dados | (entry point) |
| `helpers.py` | 40 | utilitário | ninguém (código morto) |

A coluna **Importado por** sai de `grep` pelo nome do módulo. Código morto vira achado e não deve ser reaproveitado às cegas pela Fase 3, então procure:

- módulo que ninguém importa;
- módulo importado cujos nomes importados nunca são usados (importar não é usar);
- função, constante ou export definido e nunca referenciado. Procure o nome qualificado quando houver homônimos em módulos diferentes (`models.criar_pedido` e não só `criar_pedido`).

Não são código morto: handlers ligados a rotas por decorator, `add_url_rule` ou router (o framework os chama); `__init__.py` de pacote, que roda em todo `import` do pacote; scripts executados à parte, como seed e migrations. Imports e variáveis não usados dentro de um arquivo ficam para a Fase 2; anote-os aqui só se aparecerem na leitura.

**Classificação**, para a linha `Architecture`:

| Classificação | Critério | Consequência na Fase 3 |
|---|---|---|
| Monolito em arquivo único | 1 arquivo com 3 ou mais responsabilidades | criar todas as camadas |
| Monolito com arquivos por tipo técnico | poucos arquivos com nome de camada (`models`, `controllers`), mas SQL nas rotas, regra no model ou config espalhada | criar as camadas e redistribuir o código |
| God Class | uma classe concentra 3 ou mais responsabilidades (banco, rotas, regra, integração) | quebrar a classe em camadas |
| Camadas parciais | pastas por camada existem, mas há responsabilidade na camada errada, camada faltando (sem controllers ou services) ou camada criada e não usada | reaproveitar e mover; criar só o que falta |
| Camadas completas | cada responsabilidade numa camada e dependências num só sentido (rota → controller → model) | ajustes pontuais |

Quando mais de um critério se aplica, desempate nesta ordem:

1. Uma classe concentra a maior parte do código e 3 ou mais responsabilidades: **God Class**, mesmo que haja outros arquivos.
2. Há pastas por camada (`models/`, `routes/`, `services/`): **Camadas parciais**, mesmo que os problemas dentro delas sejam os de um monolito.
3. Há vários arquivos sem pastas por camada: **Monolito com arquivos por tipo técnico**.
4. Um arquivo só: **Monolito em arquivo único**.

O critério que perdeu o desempate pode aparecer como evidência na mesma frase.

Escreva a linha em uma frase: classificação mais a evidência principal. Exemplos de forma:

- `Monolito com arquivos por tipo técnico: SQL e regra de negócio no mesmo módulo, configuração e acesso a banco no entry point`
- `God Class: uma classe abre a conexão, registra as rotas, calcula as regras e envia emails`
- `Camadas parciais: há models/ e routes/, mas a regra de negócio fica nas rotas e não existe camada de controllers`

## 10. Preenchendo o bloco PHASE 1

| Campo | Regra |
|---|---|
| Language | linguagem e versão declarada, ou `versão não declarada` com a versão local (seção 3) |
| Framework | framework e versão exata ou faixa, ORM (ou `sem ORM: SQL cru via <driver>`) e versões implícitas relevantes |
| Dependencies | só os pacotes relevantes do manifesto (seção 4), com versão, marcando os declarados e não usados |
| Domain | `<tipo de sistema> (<entidades>)` |
| Architecture | uma frase: classificação e evidência (seção 9) |
| Source files | `<N> files analyzed (~<L> lines)`, pela contagem da seção 2 |
| DB tables | motor e tabelas: `SQLite (arquivo app.db): users, orders` ou `SQLite em memória: ...` |
| Entry point | arquivo, comando e porta; passos anteriores obrigatórios, se houver (`seed: python seed.py`) |
| Endpoints | total de pares método + caminho do inventário |

Exemplo, para um projeto fictício (os campos do seu projeto saem da análise, não deste exemplo):

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      JavaScript (Node.js >=18, engines)
Framework:     Express 4.19.2 (lockfile; manifesto ^4.19.0), sem ORM: SQL cru via pg
Dependencies:  pg 8.11, jsonwebtoken 9.0, cors 2.8
Domain:        Agendamento clínico (pacientes, profissionais, consultas)
Architecture:  God Class: ClinicService registra rotas, executa SQL e envia lembretes por email
Source files:  5 files analyzed (~640 lines)
DB tables:     PostgreSQL: patients, professionals, appointments
Entry point:   src/server.js (start: npm start, port 8080 via process.env.PORT || 8080)
Endpoints:     11 routes
================================
```

Nunca use travessão nem meia-risca nos campos; separe com `:` ou `,`.
