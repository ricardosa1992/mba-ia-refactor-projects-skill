# Guidelines de arquitetura MVC (Fase 3)

Este arquivo define **onde** cada pedaço de código fica depois da refatoração: a estrutura alvo, o que cada camada faz e não faz, quem pode importar quem e como chegar lá a partir da arquitetura encontrada na Fase 1. O **como** de cada correção (código antes e depois, ordem de aplicação) está em `refactoring-playbook.md`.

**Como ler.** As regras (seções 1 a 3, 5 a 7, 9 e 11) valem para qualquer linguagem. O que muda por stack fica em tabelas e listas marcadas por linguagem ou framework: nomes de arquivo e mecanismos de rota e injeção (seção 2.2), sinais de violação (seção 4) e mecanismos do framework (seções 6 a 8). Para uma stack que não aparece nelas, a seção 8.3 diz como derivar o equivalente.

Os exemplos de código usam um domínio fictício (agendamento clínico: pacientes e consultas), o mesmo do exemplo da `project-analysis.md`. Eles mostram a forma; nomes, caminhos, portas e mensagens do projeto real saem da Fase 1, nunca dos exemplos.

Numa API JSON não há template HTML: a camada **View** é a representação HTTP do recurso, ou seja, as rotas mais a serialização da resposta. Por isso a pasta se chama `routes/` (o `views/` do MVC clássico). Se o projeto já usa `views/` para isso, mantenha o nome.

## 1. Princípios

1. **Camada por responsabilidade, não por nome.** Um arquivo em `models/` que calcula desconto e um arquivo em `routes/` que monta relatório estão na camada errada, mesmo com o nome certo. O mapa da arquitetura da Fase 1 diz o que cada arquivo faz; é ele que decide para onde o código vai.
2. **Dependências num sentido só:** rota → controller → service → model → banco. Nada aponta para trás, e nenhuma camada pula a de baixo para alcançar HTTP ou configuração.
3. **Um composition root monta tudo.** Só ele lê a configuração, cria conexões e clientes externos, instancia serviços e controllers e registra rotas e middlewares. As demais camadas recebem o que precisam.
4. **Contrato externo intacto.** Caminhos, métodos, status, nomes de campos, formato de erro, porta e comando de start continuam os mesmos (regra de ouro do SKILL.md). A estrutura muda por dentro; quem chama a API não percebe, salvo as quebras de segurança registradas no relatório.
5. **Nada de framework novo.** Use a linguagem, o framework e as bibliotecas que o projeto já declara, mais a biblioteca padrão. Não introduza ORM num projeto de SQL cru, TypeScript num projeto JavaScript nem um container de injeção de dependência: a refatoração é de arquitetura, não de stack. Dependência nova só quando uma correção de segurança não tem alternativa na biblioteca padrão nem no framework; em geral há (hash adaptativo de senha, HMAC e geração de chave aleatória existem na biblioteca padrão ou no framework das stacks comuns).
6. **A convenção do framework vence a árvore deste arquivo.** Frameworks que já impõem MVC (Django, Rails, Laravel, Spring, NestJS) têm pastas e nomes próprios: use-os. As responsabilidades e as regras de dependência continuam valendo dentro deles.

## 2. Estrutura alvo

### 2.1 Árvore canônica

Para frameworks sem convenção própria de pastas (Flask, FastAPI, Express, Koa, Fastify, Gin, net/http), todo o código da aplicação vai para `src/` (ou para a raiz de código que o projeto já tem: `src/`, `app/`, `internal/`, um pacote com o nome do projeto; não crie uma segunda). Na raiz ficam só o entry point que a pessoa já usa, os manifestos, o seed separado (se existia) e o `.env.example`.

```text
<projeto>/
├── <entry point original>        fino: mesmo comando de start e mesma porta
├── <manifesto de dependências>
├── <seed separado>               só se já existia; imports ajustados, mesmos dados, senha de SEED_PASSWORD
├── .env.example                  variáveis lidas pelo config, sem valores secretos
└── src/
    ├── <composition root>        cria e liga todas as camadas
    ├── config/                   única leitura do ambiente; logger
    ├── database                  conexão, schema e seed do boot
    ├── errors                    exceções de domínio com status HTTP
    ├── models/                   um arquivo por entidade
    ├── services/                 opcional (seção 3.4); integrações externas
    ├── controllers/              um arquivo por domínio
    ├── routes/                   camada View: um arquivo por domínio
    └── middlewares/              erro central, autenticação
```

### 2.2 Equivalência por stack

| Stack | Arquivos e nomes | Routes (View) e serialização | Composition root e injeção | Entry point |
|---|---|---|---|---|
| Python (Flask, FastAPI) | `src/` é pacote: `__init__.py` em `src/` e em cada subpasta; `snake_case` com sufixo de camada (`patient_model.py`, `appointment_controller.py`, `appointment_routes.py`); `database.py`, `errors.py` | Flask: `Blueprint` por domínio; FastAPI: `APIRouter` com `include_router`, schemas Pydantic como serialização | `src/app.py` com `create_app()`; no FastAPI, services injetados com `Depends` | o arquivo original (`app.py`, `main.py`) importa `create_app` e sobe o servidor |
| JavaScript / TypeScript (Express, Koa, Fastify) | sufixo após ponto (`patient.model.js`, `appointment.routes.ts`); `database.js`, `errors.js`, `config/index.js` | `express.Router()` por domínio, ou o agrupador do framework | `src/app.js` com `createApp()`; dependências por construtor | o arquivo do script `start`; se é o próprio `src/app.js`, ele escuta quando executado direto (`require.main === module`) |
| Go (net/http, Gin, Echo) | `internal/<camada>/` (`internal/models`, `internal/controllers`, ...), um pacote por camada; structs de handler com as dependências em campos; repositórios com `database/sql` ou GORM | `RegisterRoutes(r, h)` por domínio | `internal/app` com `New(cfg)`, passando tudo por construtor (`NewHandler(svc)`) | `cmd/<app>/main.go` |
| Java / Kotlin (Spring Boot) | pacotes `config`, `model`, `repository`, `service`, `controller`, `exception` sob o pacote base; `@Entity` + `Repository` | anotações no `@RestController` (`@GetMapping`); DTOs como serialização | injeção por construtor; beans em classes `@Configuration` | a classe `@SpringBootApplication` |
| NestJS | módulos por domínio (`appointments/appointments.controller.ts`, `.service.ts`, `.module.ts`); entidades do ORM + repositories | decorators no controller (`@Get`, `@Post`) | módulos e providers do Nest, a partir do `AppModule` | `main.ts` |
| Django | apps por domínio (`models.py`, `views.py` como controllers, `urls.py` como routes, `services.py`) | `urls.py` por app; DRF: serializers com `fields` explícitos | `settings.py` + `urls.py` do projeto; services como módulos, dependências por parâmetro | `manage.py` |
| Laravel | `app/Models` (Eloquent), `app/Http/Controllers`, `app/Services`, `app/Http/Middleware`, `config/` | `routes/api.php` com `Route::` apontando para controllers; API Resources como serialização | service container, bindings em service providers | `public/index.php` / `artisan serve` |
| Rails | `app/models` (ActiveRecord), `app/controllers`, `app/services` | `config/routes.rb` (`resources`); serializers ou `as_json(only:)` | `config/application.rb` e initializers; services recebem dependências no `initialize` | `bin/rails server` |

Em frameworks que já são MVC por convenção, a Fase 3 raramente cria pastas: o trabalho é tirar regra dos controllers (para services), tirar SQL e HTTP do lugar errado e centralizar erro e autenticação.

Regras de nome, para qualquer stack:

- **Entidade** é o substantivo da tabela no singular; **domínio** agrupa as rotas de um prefixo. Em geral coincidem; quando uma rota envolve várias entidades (um fluxo de compra, um relatório), o domínio é o fluxo (`scheduling_controller`, `report.routes`).
- Mantenha o idioma do código original: entidades em português continuam em português.
- Siga a convenção de nomes que o projeto já usa, se houver uma; a tabela acima é o padrão para quando não há.
- `utils/` só para funções puras, sem I/O, usadas por mais de uma camada. Constantes de domínio (status válidos, papéis, faixas de valores) ficam no model da entidade; constantes técnicas (porta, limites de paginação) ficam no config.
- Validação de entrada fica no controller do domínio; se dois controllers usam a mesma regra, ela vai para um módulo `validators` na raiz de código.

## 3. Responsabilidades por camada

Cada camada tem o que faz, o que não faz e o código de verificação (V1 a V8) que denuncia a violação. Os sinais de busca de cada verificação, por stack, estão na seção 4.

### 3.1 Config (`config/`)

- **Faz:** lê o ambiente uma única vez, converte tipos (porta para inteiro, debug para booleano), aplica padrões não secretos e entrega um objeto imutável ao composition root. Configura o logger.
- **Não faz:** guardar segredo literal, nem como valor padrão; abrir conexão; ser importado por models e controllers (eles recebem os valores).
- **Verificações:** V1 (leitura de ambiente fora do config), V7 (segredo literal).

### 3.2 Database

- **Faz:** abre a conexão (ou registra o ORM), cria o schema, roda o seed do boot com as mesmas condições do original (por exemplo, só quando a tabela está vazia) e oferece helper de transação.
- **Não faz:** regra de negócio, SQL de domínio, leitura do ambiente (recebe o caminho ou a URL do banco do composition root).
- **Verificações:** V4 (conexão criada fora dele); DDL e inserts de seed fora deste módulo.

### 3.3 Models (`models/`)

- **Faz:** representa a entidade e o acesso aos dados dela: consultas parametrizadas (SQL cru), repositório ou classe do ORM; regras que dependem só da própria entidade (cálculo de prazo, conferência de senha); constantes do domínio; e a **serialização com lista de campos permitidos**, sem campos sensíveis.
- **Não faz:** conhecer HTTP (objetos de request e response, status), ler configuração, orquestrar várias entidades, falar com sistemas externos.
- **Verificações:** V2 (HTTP no model); serialização do registro inteiro (`dict(row)`, `__dict__`, `SELECT *` devolvido como está), que leva colunas que não deviam sair.
- **Acesso à conexão:** o model recebe a conexão no construtor ou pede a conexão do request a um accessor do módulo de banco; nunca abre uma própria nem a guarda em variável global.

### 3.4 Services (`services/`, opcional)

Crie um service só quando a regra:

- envolve duas ou mais entidades (uma operação que grava em várias tabelas, um fluxo que cobra e confirma),
- fala com sistema externo (pagamento, email, fila, outra API), ou
- é usada por dois ou mais controllers.

Fora desses casos, o controller chama o model direto: service que só repassa a chamada é uma camada vazia.

- **Faz:** regra de negócio e orquestração, transações que envolvem várias tabelas, integrações externas atrás de uma interface pequena recebida no construtor.
- **Não faz:** HTTP, leitura de ambiente, criação da própria infraestrutura.
- **Verificações:** V2 (HTTP no service), V4 (cliente de infraestrutura criado dentro dele).

### 3.5 Controllers (`controllers/`)

- **Faz:** o fluxo de cada endpoint: lê a entrada do request, valida (presença, tipo, formato), chama service ou model, escolhe o status e devolve a resposta serializada. Erros viram exceções de `errors`, tratadas pelo handler central.
- **Não faz:** SQL, cálculo de negócio, captura genérica de exceção, criação de dependências.
- **Verificações:** V3 (acesso a dados), V5 (captura genérica); laços com soma, desconto ou contagem.
- **Forma:** uma classe por domínio com as dependências no construtor, ou funções de módulo quando o domínio não tem dependência além dos models. Escolha uma forma por projeto e use-a em todos os domínios.

### 3.6 Routes (`routes/`, a camada View)

- **Faz:** declara caminho, método e middlewares de cada endpoint e aponta para o controller. Uma função fábrica por domínio recebe o controller (e os middlewares) e devolve o agrupador de rotas do framework, para que o composition root injete as dependências.
- **Não faz:** ler o body, consultar o banco, montar resposta.
- **Verificações:** V6 (handler escrito dentro do arquivo de rotas).
- Em frameworks que declaram a rota no próprio controller (Spring, NestJS), a camada View é a anotação mais a serialização, e a V6 não se aplica.

### 3.7 Middlewares (`middlewares/`)

- **Faz:** preocupações transversais: handler central de erro, autenticação e autorização, log de request. Cada um é registrado uma vez, no composition root ou na fábrica de rotas.
- **Não faz:** regra de negócio.
- **Violação:** a mesma checagem de autenticação copiada no início de vários handlers; handler de erro registrado num ponto em que o framework não o alcança (seção 6).

### 3.8 Errors

Exceções de domínio com o status HTTP associado. Models, services e controllers lançam; só o handler central converte em resposta. Isso tira o HTTP das camadas de baixo sem perder o status. A hierarquia mínima: um erro base com status 500 e mensagem, e as especializações de validação (400), não autenticado (401), sem permissão (403), não encontrado (404) e conflito (409). O código, em Python e JS, está no T03 do playbook.

Em linguagens sem exceção (Go), o equivalente é um tipo de erro com o status, devolvido pela função e convertido em resposta por um único wrapper ou middleware.

### 3.9 Composition root e entry point

- **Composition root:** carrega o config, configura o logging, abre o banco e roda schema e seed, instancia integrações, models, services e controllers, registra middlewares, rotas e o handler de erro. É o único arquivo que conhece todas as camadas.
- **Entry point:** o arquivo que o comando de start executa. Fica fino: chama o composition root e escuta a porta do config. O comando de start da Fase 1 continua funcionando sem mudança.
- **Violação:** lógica de domínio, SQL ou rota de negócio no composition root ou no entry point.

## 4. Regras de dependência e sinais de violação

| Camada | Pode importar | Nunca importa |
|---|---|---|
| entry point | composition root, config | qualquer outra camada |
| composition root | todas | (nada é proibido; é o único) |
| routes | controllers (recebidos por parâmetro), middlewares | models, services, database, config |
| middlewares | errors, config recebido por parâmetro | controllers, services, models |
| controllers | services, models, errors, validators, utils | routes, database, config, ambiente |
| services | models, errors, utils, helper de transação de database, interfaces de integração recebidas no construtor | routes, controllers, HTTP, ambiente |
| models | database (conexão recebida ou accessor), errors, utils | routes, controllers, services, HTTP, ambiente |
| database | biblioteca do banco | qualquer camada de domínio |
| config | biblioteca padrão | qualquer outra camada |

Sem ciclos: se dois models precisam um do outro, a regra que os junta é de um service. Use o estilo de import da linguagem a partir da raiz de código (em Python, absoluto a partir do pacote: `from src.models import patient_model`).

### Sinais de violação

Rode cada verificação **nas pastas indicadas** da nova estrutura, com a ferramenta Grep e o filtro de linguagem do projeto (`type: py`, `type: js`, `glob: *.ts`, ...). Zero ocorrências é o esperado. Os padrões estão em listas, não em tabelas, para que o `|` seja copiado como está. Uma ocorrência é candidata: leia o trecho antes de mexer, porque um nome igual pode ter outro significado.

**V1. Leitura de ambiente fora de `config/`** (em toda a raiz de código, exceto `config/`)
- Python: `os\.environ|os\.getenv`
- JavaScript / TypeScript: `process\.env`
- Go: `os\.Getenv|os\.LookupEnv`
- Java / Kotlin: `System\.getenv|System\.getProperty`
- PHP: `getenv\(|\$_ENV|\$_SERVER\[` (no Laravel, `env\(` fora de `config/`)
- Ruby: `ENV\[|ENV\.fetch`

**V2. HTTP em models e services** (em `models/` e `services/`)
- Python: `from (flask|fastapi|starlette|django\.http)|request\.|jsonify|abort\(|HTTPException`
- JavaScript / TypeScript: `\breq\.|\bres\.|require\(["']express["']\)|from ["']express["']`
- Go: `http\.ResponseWriter|\*http\.Request|gin\.Context|echo\.Context`
- Java / Kotlin: `HttpServletRequest|ResponseEntity|HttpStatus`
- PHP: `\$_(GET|POST|REQUEST)|Illuminate\\Http|response\(\)`
- Ruby: `params\[|render\s+json:`

**V3. Acesso a dados em controllers e routes** (em `controllers/` e `routes/`; chamar métodos do model é permitido, SQL e driver não)
- Qualquer linguagem (`-i`): `["'\x60]\s*(select|insert|update|delete)\s`
- Python: `execute\(|executescript\(|cursor\(|session\.(add|commit|delete|query|execute)|\.query\.|\.objects\.`
- JavaScript / TypeScript: `\b(db|conn|connection|pool|knex|prisma|client)\.\w+\(|\.(findOne|findAll|findMany|findById|save|destroy)\(`
- Go: `\.(Query|QueryRow|Exec|QueryContext|ExecContext)\(|gorm\.`
- Java / Kotlin: `JdbcTemplate|EntityManager|createQuery|createNativeQuery|DriverManager`
- PHP: `DB::|->query\(|\bPDO\b|mysqli_`
- Ruby: `connection\.execute|find_by_sql`

**V4. Infraestrutura criada fora do composition root e do módulo de banco** (em toda a raiz de código, exceto o composition root, `database` e as fábricas de adaptador de `services/` que recebem a configuração por parâmetro)
- Python: `sqlite3\.connect|create_engine\(|psycopg2?\.connect|pymysql\.connect|MongoClient\(|smtplib\.SMTP|requests\.Session\(`
- JavaScript / TypeScript: `new sqlite3\.Database|createPool\(|createConnection\(|new (Pool|Client)\(|mongoose\.connect|nodemailer\.createTransport|new PrismaClient`
- Go: `sql\.Open\(|gorm\.Open\(|smtp\.Dial\(|&http\.Client\{`
- Java / Kotlin: `DriverManager\.getConnection|new \w+(Client|Template)\(` (fora de classes `@Configuration`)
- PHP: `new PDO\(|new mysqli\(|new PHPMailer`
- Ruby: `Net::SMTP\.start|PG\.connect|Mysql2::Client\.new`

**V5. Captura genérica de erro nos controllers** (em `controllers/`; o handler central cuida disso)
- Python: `except\s*:|except\s+(Exception|BaseException)`
- JavaScript / TypeScript: `\bcatch\s*(\(|\{)|res\.status\(\s*5\d\d\s*\)`
- Go: `http\.Error\(|StatusInternalServerError`
- Java / Kotlin: `catch\s*\(\s*(e\s*:\s*)?(Exception|Throwable|RuntimeException)\b`
- PHP: `catch\s*\(\s*\\?(Exception|Throwable)`
- Ruby: `rescue\s*($|=>|StandardError|Exception)`

**V6. Handler escrito dentro do arquivo de rotas** (em `routes/`; não se aplica a Spring e NestJS)
- Python: `request\.|jsonify|make_response|^\s*@\w+\.(route|get|post|put|patch|delete)\(` (o `return` da fábrica de rotas é esperado; handler no arquivo de rotas aparece como decorator de rota)
- JavaScript / TypeScript: `\(\s*req\s*,\s*res\b`
- Go: `func\s*\(\s*w\s+http\.ResponseWriter|func\s*\(\s*c\s+\*gin\.Context`
- PHP (Laravel `routes/`): `function\s*\(`
- Ruby (`config/routes.rb`): `->\s*\(|proc\s*\{|lambda`

**V7. Segredo literal:** os sinais do SEC-02 em `anti-patterns-catalog.md`, em toda a raiz de código e no entry point.

**V8. Saída sem logger:** os sinais do QLT-03 em `anti-patterns-catalog.md`, em toda a raiz de código, exceto o módulo do logger.

Para uma linguagem sem linha nesta seção, derive os padrões pela seção 8.3 e diga no resumo da Fase 3 que os sinais foram derivados.

## 5. Configuração

- **Variáveis:** nomes em maiúsculas, com o prefixo do framework quando existir. Todas listadas no `.env.example`, com valores de exemplo para as não secretas e vazias para os segredos.
- **Padrões não secretos repetem o original**, para preservar o contrato: a mesma porta, o mesmo banco (inclusive banco em memória, se era o caso), o mesmo comportamento de seed.
- **Segredo ausente nunca vira literal.**
  - Chave de sessão ou de assinatura: gere uma aleatória no boot com o gerador criptográfico da linguagem (`secrets.token_hex`, `crypto.randomBytes`, `crypto/rand`, `SecureRandom`, `random_bytes`, `SecureRandom.hex`) e registre um aviso no log. A aplicação sobe em desenvolvimento e nenhuma chave fica no código.
  - Credencial de integração externa: ausente, a integração fica desligada ou usa a implementação de desenvolvimento, escolhida explicitamente pelo config (seção 9.3). Com `APP_ENV=production`, a ausência impede o boot.
  - Credencial de acesso administrativo: ausente, as rotas protegidas recusam todo mundo (fail closed), nunca liberam.
- **Execução segura por padrão:** debug desligado e host `127.0.0.1`, ambos sobrescritos pelo ambiente. Se o original escutava em todas as interfaces, a mudança de host entra como `Contract` do finding SEC-07.
- **Arquivo `.env`:** só leia com uma biblioteca de `.env` se ela já estiver declarada no manifesto (o que também resolve a dependência declarada e não usada). Não adicione a dependência só para isso: o ambiente do processo basta.
- **Caminho de banco em arquivo é absoluto,** calculado a partir da raiz do projeto, para não depender do diretório de onde o processo é iniciado.

O código do config (Python e JS) e do `.env.example` está no T01 do playbook.

## 6. Erros: handler central

Regras, para qualquer stack:

- Um tratamento para os erros de domínio (status da exceção), um para os erros do próprio framework (rota inexistente, método não permitido, JSON inválido) preservando o status deles, e um para o resto (500 com mensagem genérica e o erro completo no log, nunca a mensagem da exceção ao cliente).
- **O formato do corpo de erro é o do original:** a mesma chave (`erro`, `error`, `message`), os mesmos campos extras que o original mandava em todo erro e o mesmo tipo de corpo (texto puro, se o original respondia texto). Se o original misturava formatos, adote o dominante e registre a padronização no resumo da Fase 3.
- Controllers não capturam exceção genérica. Capturam só uma exceção específica que precisam traduzir (violação de unicidade vira conflito, 409).

Mecanismo por framework:

| Framework | Handler central | Cuidado |
|---|---|---|
| Flask | `app.register_error_handler` / `@app.errorhandler` | um handler de `Exception` também captura `HTTPException`: registre um para `HTTPException` que preserve `err.code`, senão todo 404 e 405 vira 500 |
| FastAPI | `@app.exception_handler(AppError)` | `HTTPException` e `RequestValidationError` têm handlers próprios; mantenha o status deles |
| Django | middleware com `process_exception`; no DRF, `EXCEPTION_HANDLER` | `DEBUG=False` fora do ambiente local, senão a página de erro expõe o stack |
| Express 4 | middleware com quatro parâmetros `(err, req, res, next)`, registrado depois de todas as rotas | Promise rejeitada num handler `async` não chega ao middleware sozinha: envolva os handlers em `asyncHandler`; `express.json()` vem antes das rotas |
| Express 5, Koa, Fastify | o mesmo middleware (Express 5) ou `app.on('error')` + middleware no topo (Koa) ou `setErrorHandler` (Fastify) | Express 5 já repassa Promises rejeitadas |
| NestJS | `ExceptionFilter` global (`app.useGlobalFilters`) | `HttpException` já carrega o status |
| Spring | `@RestControllerAdvice` com `@ExceptionHandler` | não capture `Exception` nos controllers |
| Go (net/http, Gin, Echo) | handler que devolve `error` + um wrapper que converte em resposta; no Gin, middleware lendo `c.Errors` | um middleware de recover para pânico |
| Laravel | `withExceptions` em `bootstrap/app.php` (ou `App\Exceptions\Handler`) | `APP_DEBUG=false` |
| Rails | `rescue_from` no `ApplicationController` | não use `rescue Exception` nos controllers |

O código do handler central (Flask e Express 4, com `asyncHandler` e `sendError`) está no T03 do playbook.

## 7. Autenticação e autorização

- Fica em `middlewares/auth` (ou no mecanismo de guarda do framework: `Depends` no FastAPI, guard no NestJS, filtro do Spring Security, middleware do Laravel, `before_action` no Rails) e é aplicada **onde as rotas são registradas**, rota a rota ou no grupo inteiro, nunca copiada dentro dos controllers.
- Proteja exatamente as rotas dos findings SEC-03 do relatório: destrutivas, administrativas e as que alteram dados de outro usuário. Rotas públicas continuam públicas.
- Mecanismo mínimo, sem dependência nova:
  - se o projeto já emite um token no login, troque um token falso ou previsível por um assinado (HMAC com a chave do config, ou o assinador que o framework já traz) e valide-o no middleware, mantendo o nome do campo na resposta do login;
  - se não emite, use um token administrativo lido do ambiente (`ADMIN_TOKEN`), enviado em `Authorization: Bearer <token>`.
  - Compare tokens sempre em tempo constante: `hmac.compare_digest` (Python), `crypto.timingSafeEqual` (Node), `subtle.ConstantTimeCompare` (Go), `MessageDigest.isEqual` (Java), `hash_equals` (PHP), `ActiveSupport::SecurityUtils.secure_compare` (Rails).
- Sem credencial ou credencial inválida: 401. Autenticado sem o papel exigido: 403. Token administrativo não configurado: todas as chamadas protegidas recusadas (fail closed).
- O papel do usuário nunca vem do body em cadastro público (SEC-03): o controller ignora ou rejeita o campo.
- Toda rota que passa a exigir credencial é uma quebra de contrato: ela já está no `Contract` do finding e volta no resumo da Fase 3, junto com a variável de ambiente que libera o acesso. A validação segue o passo 6 do SKILL.md.

## 8. Variações por stack

As seções 8.1 e 8.2 trazem esqueletos estruturais (composition root, entry point e fábrica de rotas) para as duas stacks mais comuns em APIs pequenas; os equivalentes de outros frameworks estão na tabela da seção 2.2; a 8.3 diz o que fazer numa stack fora da lista.

### 8.1 Flask

**Composition root e entry point:**

```python
# src/app.py
import logging
from flask import Flask
from src import database
from src.config.settings import Settings
from src.controllers.appointment_controller import AppointmentController
from src.middlewares.auth import make_require_admin
from src.middlewares.error_handler import register_error_handlers
from src.routes.appointment_routes import create_appointment_routes
from src.services.notifier import create_notifier
from src.services.scheduling_service import SchedulingService

def create_app(settings=None):
    settings = settings or Settings.from_env()
    logging.basicConfig(level=settings.log_level, format="%(asctime)s %(levelname)s %(name)s: %(message)s")

    app = Flask(__name__)
    app.config["SECRET_KEY"] = settings.secret_key
    database.init_app(app, settings.db_path)  # conexão por request, schema e seed

    require_admin = make_require_admin(settings.admin_token)
    scheduling = SchedulingService(create_notifier(settings))  # integração escolhida pelo config
    app.register_blueprint(create_appointment_routes(AppointmentController(scheduling), require_admin))

    register_error_handlers(app)
    return app
```

```python
# <entry point original na raiz>: o comando de start não muda
from src.app import create_app
from src.config.settings import Settings

settings = Settings.from_env()
app = create_app(settings)

if __name__ == "__main__":
    app.run(host=settings.host, port=settings.port, debug=settings.debug)
```

**Conexão SQL cru por request** (substitui uma conexão global compartilhada entre threads): `src/database.py` com `get_connection()` sobre o `g` do Flask, `init_app()` e o helper `transaction()`; código no T04 e no T18 do playbook.

**Com Flask-SQLAlchemy:** `db = SQLAlchemy()` em `src/database.py`; `db.init_app(app)` e `db.create_all()` dentro de `with app.app_context():` no `create_app()`. Os models continuam `db.Model` em `src/models/`.

**Rotas por fábrica:**

```python
# src/routes/appointment_routes.py
from flask import Blueprint

def create_appointment_routes(controller, require_admin):
    bp = Blueprint("appointments", __name__)
    bp.get("/appointments")(controller.list_appointments)
    bp.post("/appointments")(controller.create_appointment)
    bp.delete("/appointments/<int:appointment_id>")(require_admin(controller.cancel_appointment))
    return bp
```

**Armadilhas do Flask:**

- **Caminhos.** Declare o caminho completo em cada rota, como no original. Com `url_prefix="/x"`, uma rota `"/"` vira `/x/`, e `/x` passa a responder 308 (redirect): quebra de contrato silenciosa.
- **Métodos e conversores.** Mantenha `methods` e conversores (`<int:id>`) exatamente como estavam; rota sem `methods` aceita só `GET`.
- **Endpoints.** Cada função registrada num Blueprint precisa de nome único dentro dele; dois métodos com o mesmo nome em controllers diferentes registrados no mesmo Blueprint colidem.
- **Banco de arquivo.** Confirme que o arquivo do banco continua o mesmo depois da mudança de pasta: `sqlite3.connect` relativo depende do diretório de execução (use o caminho absoluto do config); no Flask-SQLAlchemy 3.x, `sqlite:///x.db` relativo vai para a pasta `instance/` da aplicação. Com `Flask(__name__)` em `src/app.py` e `src/` como pacote, o Flask põe `instance/` na pasta acima do pacote, ou seja, a mesma raiz de antes; confira `app.instance_path` no primeiro boot e, se divergir, passe `instance_path` explícito ao `Flask()` ou use URI absoluta.
- **Import circular.** `db` e `get_connection` ficam em `src/database.py`, nunca no composition root: assim models não importam `src.app`.
- **Seed separado.** Um script de seed que importava o app e o `db` do entry point passa a importar `db` de `src.database` e a criar o app com `create_app()`; os dados inseridos e apagados não mudam, salvo as senhas, que vêm de `SEED_PASSWORD` pelo config (playbook, T01, "Senhas de seed").
- **Respostas.** `jsonify(...)` e `return dict` geram o mesmo JSON; mantenha o status explícito quando o original não usava 200.

### 8.2 Express

**Banco com Promises:** drivers de callback, como o `sqlite3`, ganham em `src/database.js` um wrapper com `run`, `get`, `all` e `transaction` que elimina o aninhamento (T05 e T18 do playbook). Driver que já devolve Promises (`pg`, `mysql2/promise`, ORMs) dispensa o wrapper; o helper de transação continua.

**Composition root e entry point no mesmo arquivo:**

```js
// src/app.js
const express = require('express');
const { loadConfig } = require('./config');
const { createLogger } = require('./config/logger');
const { openDatabase, initSchema, seed } = require('./database');
const { DoctorModel } = require('./models/doctor.model');
const { AppointmentModel } = require('./models/appointment.model');
const { PaymentModel } = require('./models/payment.model');
const { createPaymentGateway } = require('./services/payment.gateway');
const { SchedulingService } = require('./services/scheduling.service');
const { AppointmentController } = require('./controllers/appointment.controller');
const { createAppointmentRoutes } = require('./routes/appointment.routes');
const { errorHandler } = require('./middlewares/errorHandler');
const { sendError } = require('./middlewares/sendError');

async function createApp(config, logger) {
  const db = openDatabase(config.dbPath);  // uma conexão, criada aqui e injetada
  await initSchema(db);
  await seed(db);

  const doctors = new DoctorModel(db);
  const appointments = new AppointmentModel(db);
  const payments = new PaymentModel(db);
  const gateway = createPaymentGateway(config, logger);  // integração escolhida pelo config
  const scheduling = new SchedulingService({ db, doctors, appointments, payments, gateway, logger });

  const app = express();
  app.use(express.json());
  app.use(createAppointmentRoutes(new AppointmentController({ scheduling, appointments })));
  app.use(errorHandler(logger, sendError));  // sempre por último
  return app;
}

if (require.main === module) {
  const config = loadConfig();
  const logger = createLogger(config.logLevel);
  config.warnings.forEach((w) => logger.warn(w));
  createApp(config, logger)
    .then((app) => app.listen(config.port, config.host, () => logger.info(`Servidor em ${config.host}:${config.port}`)))
    .catch((err) => { logger.error(err); process.exit(1); });
}

module.exports = { createApp };
```

**Rotas por fábrica:**

```js
// src/routes/appointment.routes.js
const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createAppointmentRoutes(controller) {
  const router = express.Router();
  router.get('/appointments', asyncHandler(controller.list));
  router.post('/appointments', asyncHandler(controller.create));
  return router;
}

module.exports = { createAppointmentRoutes };
```

O controller desta fábrica está no T12 do playbook; o service, no T05.

**Armadilhas do Express:**

- **Banco em memória.** Cada conexão nova com um banco em memória (`':memory:'` no SQLite) é um banco diferente e vazio. Abra uma vez, no composition root, e injete.
- **Erros assíncronos e formato de erro.** No Express 4, todo handler `async` passa pelo `asyncHandler`, e o `sendError` reproduz o corpo de erro do original (seção 6).
- **Logger.** Sem biblioteca de log declarada, `config/logger.js` (T02 do playbook) é o único arquivo que chama `console`.
- **Ordem e transações.** Schema e seed com `await` em sequência; os limites do helper de transação numa conexão única estão no T18 do playbook.

### 8.3 Stack fora da lista

Aplique as regras das seções 1 a 7 com os idiomas da linguagem e derive o que falta assim:

1. **Estrutura:** se o framework tem convenção de pastas, use-a; senão, a árvore canônica da seção 2.1 com a convenção de nomes da linguagem.
2. **Sinais de violação (seção 4):** descubra, na documentação ou no código do projeto, (a) como a linguagem lê variáveis de ambiente (V1), (b) os tipos de request e response do framework (V2, V6), (c) as chamadas do driver ou ORM e o SQL em string (V3), (d) como se cria conexão e cliente externo (V4), (e) a construção de captura genérica de erro (V5). Escreva um padrão para cada um e rode nas mesmas pastas.
3. **Mecanismos (seções 6 e 7):** o ponto único de tratamento de erro do framework e o mecanismo de middleware ou filtro para autenticação.
4. **Resumo:** diga no resumo da Fase 3 que a stack não tinha exemplo nas referências e liste os padrões derivados.

## 9. Partindo da arquitetura encontrada

A classificação da Fase 1 (`project-analysis.md`, seção 9) decide o tamanho do trabalho. Em todas, migre **um domínio por vez** e suba a aplicação entre um domínio e outro: um erro de import aparece logo, e não no fim, misturado com outros vinte.

### 9.1 Monolito (arquivo único ou arquivos por tipo técnico)

1. Crie a raiz de código com config, database, errors, middlewares e o composition root, mantendo as rotas antigas registradas até migrá-las.
2. Para cada domínio do inventário de endpoints: extraia o acesso a dados para o model da entidade (já com queries parametrizadas), a regra para o controller ou para um service, e registre as rotas na fábrica do domínio.
3. Rotas registradas uma a uma no entry point viram agrupadores de rota por domínio, com os mesmos caminhos.
4. Rotas administrativas que estavam no entry point vão para um domínio `admin`, com o middleware de autenticação.
5. Os arquivos antigos são apagados quando o último domínio sai deles. Nada de reexportar o código novo pelos nomes antigos.

### 9.2 God Class

1. Liste os métodos da classe e dê a cada um uma camada pelo mapa da Fase 1: abertura do banco, schema e seed vão para `database`; registro de rotas para `routes/`; o corpo de cada rota se divide entre controller (entrada e resposta), service (fluxo com várias tabelas ou integração) e models (SQL).
2. Estado guardado em atributos da classe ou em variáveis de módulo (cache, contadores) sai: o que é dado vai para o banco ou é recalculado por consulta; o que é dependência é criado no composition root e injetado.
3. Módulos utilitários que misturam configuração, segredos, logging e criptografia são divididos: configuração para `config/`, hash de senha para o model ou service do usuário, logging para o logger do config.
4. A classe é removida no fim. Uma classe com o nome antigo que só delega para as novas camadas mantém o acoplamento e não conta como refatoração.

### 9.3 Integrações externas (vale para todas as arquiteturas)

Pagamento, email e qualquer chamada a outro sistema ficam numa classe com interface pequena (`charge(amount, card)`, `send(to, subject, body)`) em `services/`. O composition root escolhe a implementação pelo config: a real, quando há credencial, ou uma de desenvolvimento, explícita. A implementação de desenvolvimento:

- preserva o comportamento observável do original quando a linha de base depende dele (a mesma regra de aprovação, a mesma resposta);
- fica num arquivo próprio, com `fake` ou `dev` no nome, e registra no log que está ativa;
- é recusada no boot quando `APP_ENV=production` (lido pelo config, padrão `development`) e não há credencial real.

Assim uma decisão simulada deixa de estar escondida no meio da rota (SEC-06) e a validação continua comparável com a linha de base.

### 9.4 Camadas parciais

O projeto já tem pastas por camada; o trabalho é pôr cada responsabilidade na pasta certa sem jogar fora o que está certo.

1. **Classifique cada arquivo existente** pelo mapa da Fase 1:

   | Situação do arquivo | O que fazer |
   |---|---|
   | nome certo, responsabilidade certa (model que só define a entidade) | mova para a raiz de código mantendo o nome e o conteúdo; corrija só os findings dele |
   | nome certo, responsabilidade a mais (rota que calcula, model que conhece HTTP) | mantenha o arquivo na camada do nome e extraia o excedente para a camada certa |
   | camada faltando (não há controllers; services só no nome) | crie a camada e mova para ela a lógica que estava nas rotas |
   | camada criada e não usada (helper que ninguém chama, enquanto as rotas reimplementam a regra) | use o helper se ele estiver correto e apague as cópias; se estiver errado ou sobrar, apague-o |
   | rotas de um domínio declaradas no arquivo de outro | mova para a fábrica do domínio certo, com os mesmos caminhos |
   | código morto (QLT-06) | apague; não reaproveite às cegas |

2. **Métodos do model que as rotas ignoravam** (uma regra de cálculo, um serializador) passam a ser a fonte única da regra; as cópias nas rotas saem (QLT-02).
3. **Services existentes acoplados** (criam o próprio cliente externo, guardam estado em memória) passam a receber as dependências no construtor e são instanciados uma vez no composition root.
4. **Utilitários** ficam só com as funções puras usadas; constantes de domínio vão para o model da entidade, e os outros arquivos passam a usá-las em vez dos literais repetidos.
5. **Não renomeie por renomear.** Mova e ajuste imports; trocar nomes que já estão certos só aumenta o diff que a pessoa precisa revisar.

### 9.5 Camadas completas

Mantenha a estrutura e aplique só as transformações dos findings. Mover pastas sem que um finding peça não é necessário: a estrutura já atende ao checklist.

## 10. Onde cada finding é resolvido

A tabela "ID do catálogo → transformação → camada do código corrigido" está no índice do `refactoring-playbook.md` (seção 2). A transformação diz o como; a camada segue as responsabilidades da seção 3 deste arquivo.

## 11. Conferência da estrutura

Ao final da Fase 3, antes de imprimir o resumo, confira cada item do checklist "Fase 3: Refatoração" do desafio com a evidência indicada. Os códigos V1 a V8 são as verificações da seção 4, com os sinais da stack do projeto (ou os derivados pela seção 8.3). O resultado vai para a seção `## MVC Checklist` do resumo, um item por linha com a evidência; um item sem evidência é ✗.

| Item do checklist | Evidência |
|---|---|
| Estrutura de diretórios segue padrão MVC | a árvore da seção 2.1, ou a convenção do framework (seção 2.2), com models, controllers, routes, middlewares, config e o composition root; services quando a seção 3.4 pedir |
| Configuração extraída para módulo de config | V1 e V7 com zero ocorrências; `.env.example` existe |
| Models criados para abstrair dados | V3 com zero ocorrências: todo acesso a dados está em models (ou em database, para schema e seed) |
| Views/Routes separadas | todas as rotas do inventário registradas na camada de rotas; V6 com zero ocorrências |
| Controllers concentram o fluxo | cada rota aponta para um controller; V2 com zero ocorrências em models e services |
| Error handling centralizado | um handler registrado no composition root; V5 com zero ocorrências |
| Entry point claro | o comando de start original sobe a aplicação pelo composition root; o entry point não tem rota, SQL nem regra |
| Aplicação inicia sem erros | passo 6 do SKILL.md |
| Endpoints originais respondem | passo 6 do SKILL.md, com as quebras de contrato do relatório |

V4 e V8 não são itens do checklist, mas entram na mesma conferência: infraestrutura criada fora do composition root é o ARC-04 voltando, e saída sem logger é o QLT-03.

Na árvore `New Project Structure` do resumo, anote ao lado de cada arquivo de onde veio o código quando ele foi movido ou extraído (`appointment_model.py  (de models.py:120-210)`). É o que permite à pessoa comparar a estrutura antes e depois sem abrir o diff inteiro.
