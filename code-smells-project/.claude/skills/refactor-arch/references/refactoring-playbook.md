# Playbook de refatoração (Fase 3)

Este arquivo diz **como** corrigir cada finding: a transformação, o código antes e depois, a ordem segura de aplicação e a conferência final. **Onde** o código corrigido mora (estrutura alvo, responsabilidades, regras de dependência, armadilhas de cada framework) está em `mvc-guidelines.md`; os esqueletos de composition root, entry point e fábrica de rotas estão lá, na seção 8, e não se repetem aqui.

Os exemplos usam o domínio fictício das outras referências (agendamento clínico: pacientes, médicos, consultas e pagamentos), em Python (Flask, com `sqlite3` ou Flask-SQLAlchemy) e JavaScript (Express 4, com `sqlite3`). Eles mostram a forma da correção; tabelas, campos, mensagens, portas e formato de erro saem do projeto real. O comentário na primeira linha de um bloco "depois" é o arquivo da estrutura alvo onde o código fica; `(trecho)` indica parte do arquivo.

## 1. Como usar

1. Todo finding do relatório termina com `(Playbook: <nome>)`. O nome é o de uma transformação da seção 4; o índice (seção 2) faz o caminho inverso, do ID do catálogo para a transformação e para a camada.
2. Aplique na **ordem da seção 3**, não na ordem do relatório: o relatório ordena por gravidade; a refatoração, pelo que mantém a aplicação de pé entre um passo e outro.
3. Cada transformação traz **Resolve** (IDs do catálogo), **Passos**, **Antes** e **Depois**, **Armadilhas** e **Confira**. O "Confira" roda os sinais do catálogo e as verificações V1 a V8 da `mvc-guidelines.md` (seção 4) no código novo; zero ocorrências é o esperado, e uma ocorrência que sobra é lida antes de virar ✗.
4. **Stack sem exemplo aqui:** aplique os passos com os idiomas da linguagem e os mecanismos do framework (`mvc-guidelines.md`, seções 2.2 e 6 a 8) e diga no resumo da Fase 3 quais transformações foram adaptadas.
5. Transformação que não cabe (depende de algo fora do projeto, ou quebraria um contrato que o relatório não prevê) não é aplicada pela metade: o motivo vai para a tabela `Changes` do resumo.

## 2. Índice

| ID | Transformação | Camada do código corrigido |
|---|---|---|
| SEC-01 | T08 queries parametrizadas | models |
| SEC-02 | T01 configuração via variáveis de ambiente | config + `.env.example` |
| SEC-03 | T19 middleware de autenticação e autorização | middlewares/auth, aplicado no registro das rotas; controller ignora papel vindo do body |
| SEC-04 | T09 serialização com lista de campos permitidos | model (serialização); logger (mascaramento) |
| SEC-05 | T20 hash de senha com algoritmo adaptativo | model ou service do usuário; seed com o hash novo |
| SEC-06 | T17 isolar integração externa atrás de uma interface | services, implementação escolhida pelo config |
| SEC-07 | T01 configuração via variáveis de ambiente | config + entry point |
| SEC-08 | T21 remover interpretação de entrada do cliente | controller (lista fechada) ou remoção da rota, como `Contract` |
| ARC-01 | T07 extrair model; T12 extrair controller e service | todas, pela `mvc-guidelines.md`, seção 9.2 |
| ARC-02 | T12 extrair controller e service; T07 extrair model | services e controllers |
| ARC-03 | T04 remover estado global com injeção de dependência | database e composition root |
| ARC-04 | T06 injeção de dependência pelo composition root; T17 | composition root (instancia) + construtores (recebem) |
| ARC-05 | T05 callbacks para async/await | database (interface assíncrona) + services e controllers |
| ARC-06 | T18 transação explícita e integridade referencial | services (transação) + schema em database |
| ARC-07 | T01; T07 extrair model (schema e seed no módulo de banco) | database, chamado pelo composition root |
| ARC-08 | T14 rotas por domínio (Blueprint / Router) com middlewares | routes + middlewares |
| PRF-01 | T10 N+1 para JOIN ou eager loading | models |
| PRF-02 | T11 agregação no banco e paginação opcional | models (consulta) + controller (parâmetros opcionais) |
| ERR-01, ERR-02 | T03 error handler central | errors + middlewares/error_handler |
| QLT-01 | T13 validação de entrada na borda | controllers (ou `validators` compartilhado) |
| QLT-02 | T15 consolidar duplicação em função ou método do model | model ou service, chamado de todos os lugares |
| QLT-03 | T02 logging configurado no composition root | config (logger) + composition root |
| QLT-04 | T16 constantes nomeadas | model da entidade ou config |
| QLT-05, QLT-06, QLT-07 | T23 limpeza de legibilidade | onde o código estiver, ao movê-lo; manifesto para dependência morta |
| DEP-01 | T22 substituir API deprecated | onde a API é usada, já na nova camada |
| fora do catálogo | a transformação mais próxima, ou a correção descrita no finding | pela responsabilidade (`mvc-guidelines.md`, seção 3) |

## 3. Ordem segura de aplicação

A cada etapa a aplicação sobe e responde como na linha de base, descontadas só as quebras previstas no `Contract` dos findings. Assim, uma diferença de status entre etapas é sempre um erro da refatoração, e aparece perto de onde nasceu.

| Etapa | Transformações | Por que nesta posição |
|---|---|---|
| 1. Fundação | T01 config, T02 logging, T03 errors e handler central, T04 conexão sem estado global, T05 interface assíncrona do banco; composition root e entry point fino (`mvc-guidelines.md`, seção 8) | todas as outras dependem destas peças; ao fim da etapa a aplicação sobe pelo composition root, ainda com as rotas antigas registradas |
| 2. Um domínio por vez | T07 extrair model (já com T08, T09, T10 e T11 nas queries que se movem), T12 controller e service, T06 injeção, T13 validação, T14 rotas, T15 duplicação, T16 constantes | a query que sai da rota já entra no model parametrizada e com a lista de campos: copiar o SQL concatenado e corrigir depois deixa uma janela em que o finding parece resolvido e não está |
| 3. Integrações e integridade | T17 integração atrás de interface, T18 transações | precisam dos services da etapa 2 |
| 4. Segurança de acesso | T19 autenticação, T20 hash de senha, T21 remover interpretação | mudam status e corpo de propósito; com a estrutura pronta, cada uma entra num ponto só (fábrica de rotas, model do usuário, controller) |
| 5. Acabamento | T22 APIs deprecated, T23 limpeza; apagar os arquivos antigos e as dependências mortas | com o código no lugar final, cada troca é feita uma vez |

Entre um domínio e outro, e no fim de cada etapa, suba a aplicação e chame os endpoints afetados com as regras da linha de base (SKILL.md, passo 2). Um import quebrado aparece na hora, sozinho, e não no fim, misturado com outros vinte.

## 4. Transformações

### T01 · Configuração via variáveis de ambiente

**Resolve:** SEC-02, SEC-07, ARC-07 (caminho do banco fixo).

**Passos**
1. Liste os literais dos findings SEC-02 e SEC-07 e os valores de execução: porta, host, debug, caminho do banco, URLs e credenciais de integração.
2. Crie o config com as regras da `mvc-guidelines.md`, seção 5: lê o ambiente uma vez, padrões não secretos iguais aos do original, segredo ausente nunca vira literal.
3. Troque cada uso do literal pelo valor que o composition root entrega; nenhum outro módulo lê o ambiente.
4. Escreva o `.env.example` com todas as variáveis.
5. No resumo, recomende trocar os segredos que estavam no código: continuam no histórico do git e devem ser tratados como vazados.

**Antes**

```python
app = Flask(__name__)
app.config["SECRET_KEY"] = "clinica-chave-fixa"
SMTP_PASSWORD = "senha-do-smtp"
DB_PATH = "clinic.db"
# ...
app.run(host="0.0.0.0", port=5000, debug=True)
```

```js
module.exports = { port: 8080, dbPath: 'clinic.db', gatewayKey: 'pk_live_EXEMPLO', adminPassword: 'admin123' };
```

**Depois**

```python
# src/config/settings.py
import logging
import os
import secrets
from dataclasses import dataclass
from pathlib import Path
from typing import Optional

BASE_DIR = Path(__file__).resolve().parents[2]  # raiz do projeto

@dataclass(frozen=True)
class Settings:
    app_env: str
    secret_key: str
    db_path: str
    host: str
    port: int
    debug: bool
    admin_token: Optional[str]
    smtp_url: Optional[str]
    log_level: str

    @classmethod
    def from_env(cls):
        secret_key = os.environ.get("SECRET_KEY")
        if not secret_key:
            secret_key = secrets.token_hex(32)
            logging.getLogger(__name__).warning("SECRET_KEY ausente: usando chave aleatória deste processo")
        return cls(
            app_env=os.environ.get("APP_ENV", "development"),               # "production" recusa integração fake
            secret_key=secret_key,
            db_path=os.environ.get("DB_PATH", str(BASE_DIR / "clinic.db")),  # o banco do projeto original
            host=os.environ.get("HOST", "127.0.0.1"),
            port=int(os.environ.get("PORT", "5000")),                       # a porta do projeto original
            debug=os.environ.get("APP_DEBUG") == "1",
            admin_token=os.environ.get("ADMIN_TOKEN") or None,
            smtp_url=os.environ.get("SMTP_URL") or None,                     # ausente: notificador de desenvolvimento
            log_level=os.environ.get("LOG_LEVEL", "INFO"),
        )
```

```js
// src/config/index.js
const crypto = require('crypto');
const path = require('path');

const ROOT_DIR = path.resolve(__dirname, '..', '..');  // raiz do projeto

function loadConfig(env = process.env) {
  const warnings = [];  // o config não tem logger: o entry point registra os avisos
  let sessionSecret = env.SESSION_SECRET;
  if (!sessionSecret) {
    sessionSecret = crypto.randomBytes(32).toString('hex');
    warnings.push('SESSION_SECRET ausente: usando chave aleatória deste processo');
  }
  const dbPath = env.DB_PATH || 'clinic.db';        // o banco do original (arquivo ou ':memory:')
  return Object.freeze({
    appEnv: env.APP_ENV || 'development',           // 'production' recusa integração fake
    host: env.HOST || '127.0.0.1',
    port: Number(env.PORT || 8080),                 // a porta do projeto original
    dbPath: dbPath === ':memory:' ? dbPath : path.resolve(ROOT_DIR, dbPath),
    sessionSecret,
    adminToken: env.ADMIN_TOKEN || null,
    paymentApiKey: env.PAYMENT_API_KEY || null,     // ausente: gateway de desenvolvimento
    paymentUrl: env.PAYMENT_URL || null,
    logLevel: env.LOG_LEVEL || 'info',
    warnings,
  });
}

module.exports = { loadConfig };
```

```dotenv
# .env.example: variáveis lidas pelo config; segredos ficam vazios
APP_ENV=development
HOST=127.0.0.1
PORT=5000
APP_DEBUG=0
DB_PATH=
SECRET_KEY=
ADMIN_TOKEN=
SMTP_URL=
SEED_PASSWORD=
LOG_LEVEL=INFO
```

**Armadilhas**
- Fallback literal para segredo (`os.environ.get("SECRET_KEY", "dev")`, `env.JWT_SECRET || 'abc'`) continua sendo SEC-02.
- O banco padrão é o do original, inclusive banco em memória; caminho relativo vira absoluto a partir da raiz do projeto.
- `127.0.0.1` no lugar de `0.0.0.0` é quebra intencional: vai no `Contract` do SEC-07 e no `How to run` (`HOST=0.0.0.0` para container).
- **Senhas de seed.** Todo seed que cria usuários, o que roda no boot e o script separado (`seed.py`, `npm run seed`), lê a senha de uma variável (`SEED_PASSWORD`) pelo config; ausente, cria os usuários com senha aleatória, sem registrar o valor, e avisa no log. Senha literal num script de seed separado continua sendo SEC-02: deixá-la no código contradiz a recomendação do relatório. O resto do que o seed insere e apaga (nomes, emails, papéis, demais tabelas) não muda (regra de ouro do SKILL.md), e a senha é gravada com o hash novo (T20). `SEED_PASSWORD` entra no `.env.example`, no README e no `How to run`; a validação define a variável no ambiente do processo antes de rodar o seed e usa essa senha como credencial de desenvolvimento.

```python
# seed.py (script separado, trecho): mesmos usuários, senha do ambiente
settings = Settings.from_env()  # o config lê SEED_PASSWORD
if not settings.seed_password:
    logger.warning("SEED_PASSWORD ausente: usuários do seed criados com senhas aleatórias")

def seed_user_password():
    return settings.seed_password or secrets.token_urlsafe(16)  # o valor aleatório nunca vai para o log

u1.set_password(seed_user_password())  # antes: u1.set_password('1234')
```

**Confira:** V1 e V7 com zero ocorrências; sinais do SEC-07 com zero; sinal de senha de seed em literal do SEC-02 com zero em todo o projeto, inclusive no script de seed separado; toda variável lida pelo config está no `.env.example`; a aplicação sobe sem nenhuma variável definida, só com os avisos esperados.

### T02 · Logging configurado no composition root

**Resolve:** QLT-03 (e, com T09, o mascaramento dos logs do SEC-04).

**Passos**
1. Configure o logger uma vez, no composition root, com o nível do config e formato com horário, nível e origem: em Python, `logging.basicConfig` no `create_app()` (`mvc-guidelines.md`, seção 8.1); em JS sem biblioteca de log declarada, o `config/logger.js` abaixo.
2. Cada módulo pede o seu logger (`logging.getLogger(__name__)`) ou recebe o do composition root.
3. Troque `print` e `console.*` pelo nível certo: fluxo normal `info`, situação inesperada e recuperável `warning`, falha `error` (em Python, `logger.exception` dentro do `except`, que leva o stack).
4. Nenhum log leva senha, token, segredo ou cartão sem máscara (T09).

**Antes**

```python
print(f"Consulta {appointment_id} criada para {email}")
print("ERRO ao enviar email: " + str(e))
```

```js
console.log('[LOG] Agendando consulta ' + id + ' cartao ' + cardNumber);
```

**Depois**

```python
# src/services/scheduling_service.py (trecho)
import logging

logger = logging.getLogger(__name__)

logger.info("Consulta %s agendada", appointment_id)
logger.exception("Falha ao enviar a notificação da consulta %s", appointment_id)  # dentro do except
```

```js
// src/config/logger.js: o único arquivo que chama console
const LEVELS = { error: 0, warn: 1, info: 2, debug: 3 };

function createLogger(level = 'info') {
  const max = LEVELS[level] ?? LEVELS.info;
  const write = (name, out) => (...args) => {
    if (LEVELS[name] <= max) out(new Date().toISOString(), name.toUpperCase(), ...args);
  };
  return {
    error: write('error', console.error),
    warn: write('warn', console.warn),
    info: write('info', console.log),
    debug: write('debug', console.log),
  };
}

module.exports = { createLogger };
```

**Armadilhas**
- Em Python, passe os valores como argumentos (`logger.info("... %s", x)`): a mensagem só é montada se o nível estiver ativo.
- Scripts executados à parte (seed, migrations) podem manter `print` para mostrar progresso (o catálogo não conta como finding).

**Confira:** V8 com zero ocorrências fora do módulo do logger e dos scripts separados.

### T03 · Error handler central

**Resolve:** ERR-01, ERR-02.

**Passos**
1. Crie o módulo `errors` com a hierarquia mínima: um erro base com status 500 e as especializações 400, 401, 403, 404 e 409.
2. Registre o handler central pelo mecanismo do framework (`mvc-guidelines.md`, seção 6), com o formato de erro do original.
3. Em cada handler antigo, tire o `try/except` genérico; onde havia resposta de erro de negócio, lance a exceção de domínio com a mesma mensagem e o mesmo status.
4. Capture só a exceção específica que precisa de tradução (violação de unicidade vira 409), no model ou service que conhece a causa.
5. Erro engolido (ERR-02): registre e propague. Se o fluxo pode mesmo seguir sem a operação (uma notificação opcional), capture a exceção específica, registre com o stack e siga, de forma explícita.

**Antes**

```python
@app.route("/patients/<int:patient_id>")
def get_patient(patient_id):
    try:
        row = db.execute("SELECT * FROM patients WHERE id = ?", (patient_id,)).fetchone()
        if row is None:
            return jsonify({"error": "Paciente não encontrado"}), 404
        return jsonify(dict(row))
    except Exception as e:
        return jsonify({"error": str(e)}), 500

def send_reminder(email):
    try:
        mailer.send(email)
    except:
        pass
```

```js
app.get('/patients/:id', (req, res) => {
  db.get('SELECT * FROM patients WHERE id = ?', [req.params.id], (err, row) => {
    if (err) return res.status(500).send(err.message);
    if (!row) return res.status(404).json({ msg: 'not found' });
    res.json(row);
  });
});
```

**Depois**

```python
# src/errors.py
class AppError(Exception):
    status_code = 500

    def __init__(self, message, status_code=None):
        super().__init__(message)
        self.message = message
        if status_code is not None:
            self.status_code = status_code

class ValidationError(AppError): status_code = 400
class UnauthorizedError(AppError): status_code = 401
class ForbiddenError(AppError): status_code = 403
class NotFoundError(AppError): status_code = 404
class ConflictError(AppError): status_code = 409
```

```python
# src/middlewares/error_handler.py
import logging
from flask import jsonify
from werkzeug.exceptions import HTTPException
from src.errors import AppError

ERROR_KEY = "error"  # a chave que o projeto original usa nas respostas de erro
logger = logging.getLogger(__name__)

def register_error_handlers(app):
    @app.errorhandler(AppError)
    def handle_app_error(err):
        return jsonify({ERROR_KEY: err.message}), err.status_code

    @app.errorhandler(HTTPException)
    def handle_http_error(err):
        return jsonify({ERROR_KEY: err.description}), err.code

    @app.errorhandler(Exception)
    def handle_unexpected(err):
        logger.exception("Erro não tratado")
        return jsonify({ERROR_KEY: "Erro interno"}), 500
```

```python
# src/controllers/patient_controller.py (trecho)
def get_patient(self, patient_id):
    patient = patient_model.find_by_id(patient_id)
    if patient is None:
        raise NotFoundError("Paciente não encontrado")
    return jsonify(patient_model.to_public(patient))

# src/models/patient_model.py (trecho): só a exceção que tem tradução
def create(name, email, password, role=ROLE_PATIENT):
    try:
        with transaction() as conn:
            cur = conn.execute(
                "INSERT INTO patients (name, email, password, role) VALUES (?, ?, ?, ?)",
                (name, email, generate_password_hash(password), role),
            )
    except sqlite3.IntegrityError:
        raise ConflictError("Email já cadastrado") from None
    return find_by_id(cur.lastrowid)

# src/services/reminder_service.py (trecho): falha opcional, registrada e explícita
def send_reminder(self, email):
    try:
        self.notifier.send(email, "Lembrete", "Sua consulta é amanhã")
    except OSError:
        logger.exception("Lembrete não enviado; o agendamento continua válido")
```

```js
// src/errors.js
class AppError extends Error {
  constructor(message, statusCode = 500) {
    super(message);
    this.statusCode = statusCode;
  }
}
class ValidationError extends AppError { constructor(m) { super(m, 400); } }
class UnauthorizedError extends AppError { constructor(m) { super(m, 401); } }
class ForbiddenError extends AppError { constructor(m) { super(m, 403); } }
class NotFoundError extends AppError { constructor(m) { super(m, 404); } }
class ConflictError extends AppError { constructor(m) { super(m, 409); } }

module.exports = { AppError, ValidationError, UnauthorizedError, ForbiddenError, NotFoundError, ConflictError };
```

```js
// src/middlewares/asyncHandler.js
module.exports = (fn) => (req, res, next) => Promise.resolve(fn(req, res, next)).catch(next);

// src/middlewares/sendError.js: o formato de erro do original, num lugar só
const sendError = (res, status, message) => res.status(status).json({ error: message });
// original que respondia texto: (res, status, message) => res.status(status).send(message)
module.exports = { sendError };

// src/middlewares/errorHandler.js: registrado depois de todas as rotas
function errorHandler(logger, sendError) {
  return (err, req, res, next) => {
    if (res.headersSent) return next(err);
    if (err.type === 'entity.parse.failed') return sendError(res, 400, 'JSON inválido');
    const status = err.statusCode || 500;
    if (status >= 500) logger.error(err);
    return sendError(res, status, status >= 500 ? 'Erro interno' : err.message);
  };
}
module.exports = { errorHandler };
```

**Armadilhas**
- Flask: sem o handler de `HTTPException`, o de `Exception` transforma todo 404 e 405 em 500. Express 4: handler `async` sem `asyncHandler` deixa a requisição pendurada (`mvc-guidelines.md`, seção 6).
- O corpo de erro é o do original (chave, campos extras, texto ou JSON). Se o original misturava formatos, adote o dominante e registre a padronização no resumo.
- A resposta 500 nunca leva a mensagem da exceção; o stack vai para o log.

**Confira:** V5 com zero ocorrências; sinais do ERR-01 (`str(e)`, `err.message` dentro de respostas) com zero; rota inexistente, JSON inválido e erro de validação respondem no formato do original; o handler é registrado uma vez, no composition root.

### T04 · Remover estado global com injeção de dependência

**Resolve:** ARC-03.

**Passos**
1. Para cada variável do finding, decida pelo papel dela:
   - **conexão:** por request (Flask, com `g`) ou criada uma vez no composition root e injetada (Express, banco em memória);
   - **dado** (contador, total acumulado, lista usada como banco): passa a ser lido do banco por consulta;
   - **cache realmente necessário:** objeto criado no composition root e injetado, com limite e expiração;
   - **configuração:** vai para o config (T01).
2. Remova `global`, `check_same_thread=False` e os exports de objetos mutáveis.

**Antes**

```python
_conn = None

def get_db():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect("clinic.db", check_same_thread=False)
    return _conn
```

```js
let cache = {};
let totalRevenue = 0;
function recordPayment(amount) { totalRevenue += amount; }
module.exports = { cache, totalRevenue, recordPayment };
```

**Depois**

```python
# src/database.py (trecho: conexão por request)
import sqlite3
from flask import current_app, g

def get_connection():
    if "db" not in g:
        g.db = sqlite3.connect(current_app.config["DB_PATH"])
        g.db.row_factory = sqlite3.Row
        g.db.execute("PRAGMA foreign_keys = ON")  # T18
    return g.db

def close_connection(_exc=None):
    conn = g.pop("db", None)
    if conn is not None:
        conn.close()

def init_app(app, db_path):
    app.config["DB_PATH"] = db_path
    app.teardown_appcontext(close_connection)
    with app.app_context():
        conn = get_connection()
        create_schema(conn)  # T07
        seed_if_empty(conn)  # mesmas condições e mesmos dados do seed original
```

```js
// src/models/payment.model.js (trecho): o total sai do banco, não de um contador em memória
const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });

class PaymentModel {
  constructor(db) {
    this.db = db;  // a conexão única, criada no composition root
  }

  async totalRevenue() {
    const row = await this.db.get('SELECT COALESCE(SUM(amount), 0) AS total FROM payments WHERE status = ?', [PAYMENT_STATUS.PAID]);
    return row.total;
  }
}
```

**Armadilhas**
- Contador em memória zera a cada reinício e diverge entre processos; se ele alimentava um campo da resposta, o valor calculado pela consulta mantém o campo.
- O `g` do Flask só existe dentro de um contexto: o boot e os scripts usam `with app.app_context():`.
- Banco em memória: uma conexão nova é um banco vazio (`mvc-guidelines.md`, seção 8.2).

**Confira:** sinais do ARC-03 com zero ocorrências (`global`, `check_same_thread`, `let`/`var` de módulo com estado alterado depois do boot).

### T05 · Callbacks para async/await

**Resolve:** ARC-05 (e o `err` ignorado em callbacks do ERR-02).

**Passos**
1. Embrulhe o driver de callback em Promises num lugar só, o módulo de banco (`util.promisify` ou o wrapper abaixo). Driver que já devolve Promises (`pg`, `mysql2/promise`, ORMs) dispensa este passo.
2. Reescreva cada fluxo aninhado como uma função `async` com `await` em sequência. Contador manual de conclusão vira `Promise.all`; se o laço faz uma consulta por item, a correção é T10, não `Promise.all`.
3. Erro vira rejeição (`throw`) e chega ao handler central pelo `asyncHandler` (T03). `self = this` some com arrow functions.
4. Schema e seed do boot também em sequência, com `await`, antes do `listen`.

**Antes**

```js
const self = this;
app.post('/appointments', (req, res) => {
  self.db.get('SELECT * FROM doctors WHERE id = ?', [req.body.doctorId], (err, doctor) => {
    if (!doctor) return res.status(404).send('Médico não encontrado');
    self.db.run('INSERT INTO appointments (doctor_id) VALUES (?)', [doctor.id], function (err) {
      const appointmentId = this.lastID;
      self.db.run('INSERT INTO payments (appointment_id, amount) VALUES (?, ?)', [appointmentId, doctor.price], (err) => {
        res.json({ id: appointmentId });
      });
    });
  });
});
```

```python
def book(data, done):
    find_doctor(data["doctor_id"], lambda doctor:
        charge(data["card"], doctor.price, lambda payment:
            create_appointment(data["patient_id"], doctor.id, lambda appointment:
                done({"id": appointment.id}))))
```

**Depois**

```js
// src/database.js
const sqlite3 = require('sqlite3');

function openDatabase(filename) {
  const raw = new sqlite3.Database(filename);
  const db = {
    run: (sql, params = []) => new Promise((resolve, reject) => {
      raw.run(sql, params, function onRun(err) {  // function: lastID e changes vêm de this
        if (err) reject(err); else resolve({ lastID: this.lastID, changes: this.changes });
      });
    }),
    get: (sql, params = []) => new Promise((resolve, reject) => {
      raw.get(sql, params, (err, row) => (err ? reject(err) : resolve(row)));
    }),
    all: (sql, params = []) => new Promise((resolve, reject) => {
      raw.all(sql, params, (err, rows) => (err ? reject(err) : resolve(rows)));
    }),
  };
  // db.transaction: T18
  return db;
}

// initSchema(db) e seed(db): o DDL e o seed do original, com await em sequência

module.exports = { openDatabase, initSchema, seed };
```

```js
// src/services/scheduling.service.js (trecho)
schedule = async ({ doctorId, patientId, cardNumber }) => {
  const doctor = await this.doctors.findById(doctorId);
  if (!doctor) throw new NotFoundError('Médico não encontrado');
  const { approved } = await this.gateway.charge(doctor.price, cardNumber);  // T17
  const status = approved ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
  return this.db.transaction(async () => {  // T18: vaga, consulta e pagamento, tudo ou nada
    if (!(await this.doctors.takeSlot(doctor.id))) throw new ConflictError('Sem horários disponíveis');
    const appointmentId = await this.appointments.create(patientId, doctor.id);
    await this.payments.create(appointmentId, doctor.price, status);
    return { id: appointmentId, status };
  });
};
```

```python
# src/services/booking_service.py (trecho)
def book(self, data):
    doctor = self.doctors.find(data["doctor_id"])
    payment = self.gateway.charge(doctor.price, data["card"])
    return self.appointments.create(data["patient_id"], doctor.id, payment.id)
```

**Armadilhas**
- `forEach(async ...)` não espera ninguém: use `for...of` com `await` ou `Promise.all`.
- O wrapper usa `function` no `run` porque `lastID` e `changes` vêm do `this` do driver.
- Uma promise sem `await` nem `catch` vira erro solto no processo; todo caminho termina em `await` ou no `asyncHandler`.

**Confira:** sinais do ARC-05 com zero ocorrências (callback de erro indentado, `pending--`, `self = this`); nenhum callback `(err, ...)` fora do módulo de banco.

### T06 · Injeção de dependência pelo composition root

**Resolve:** ARC-04.

**Passos**
1. Toda criação de infraestrutura (conexão, cliente SMTP ou HTTP, SDK) sai das classes de negócio e dos módulos de rotas e vai para o composition root, ou para uma fábrica de adaptador em `services/` que recebe o config por parâmetro (T17).
2. A classe recebe a dependência no construtor; a função, por parâmetro. Nada de valor padrão que crie a dependência real (`notifier=None` virando `SmtpNotifier()`): isso esconde o acoplamento.
3. Instâncias de módulo (`service = NotificationService()` no arquivo de rotas) somem; o composition root cria uma e passa adiante.
4. I/O externo dentro do request ganha timeout, no adaptador.

**Antes**

```python
class NotificationService:
    def __init__(self):
        self.smtp = smtplib.SMTP("smtp.clinica.example", 587)
        self.sent = []

notification_service = NotificationService()  # no módulo de rotas
```

```js
class SchedulingService {
  constructor() {
    this.db = new sqlite3.Database('clinic.db');
    this.mailer = nodemailer.createTransport({ host: 'smtp.clinica.example' });
  }
}
```

**Depois**

```python
# src/services/scheduling_service.py (trecho)
class SchedulingService:
    def __init__(self, notifier):
        self.notifier = notifier  # qualquer objeto com send(to, subject, body)

# num teste, sem SMTP
class RecordingNotifier:
    def __init__(self):
        self.sent = []

    def send(self, to, subject, body):
        self.sent.append((to, subject))

service = SchedulingService(RecordingNotifier())
```

```js
// src/services/scheduling.service.js (trecho)
class SchedulingService {
  constructor({ db, doctors, appointments, payments, gateway, logger }) {
    Object.assign(this, { db, doctors, appointments, payments, gateway, logger });  // tudo chega pronto do composition root
  }
}
```

**Armadilhas**
- Sem container de injeção (`mvc-guidelines.md`, princípio 5): construtores e o composition root bastam.
- Em Flask, models como funções de módulo que pedem a conexão do request a `get_connection()` contam como injetados (`mvc-guidelines.md`, seção 3.3).

**Confira:** V4 com zero ocorrências; sinal do ARC-04 `^\w+\s*=\s*\w+(Service|Client|Manager)\(\)` com zero fora do composition root.

### T07 · Extrair model

**Resolve:** ARC-01, ARC-02 (acesso a dados no lugar errado), ARC-07 (schema e seed num módulo de banco próprio).

**Passos**
1. Para cada entidade, crie o model (`mvc-guidelines.md`, seção 3.3) e mova para ele todo SQL ou chamada de ORM da entidade, achando cada um pelo mapa da Fase 1 (rotas, controllers, módulos de dados, God Class).
2. Ao mover, reescreva a query com placeholders (T08), troque `SELECT *` pela lista de colunas e devolva o registro pela serialização com campos permitidos (T09).
3. DDL e seed do boot vão para o módulo de banco (`create_schema`, `seed_if_empty`), chamados pelo composition root com as mesmas condições do original (por exemplo, seed só com tabela vazia).
4. O chamador passa a usar o método do model, e o SQL some do arquivo de origem.

**Antes**

```python
# controllers.py
def list_appointments():
    rows = get_db().execute(
        "SELECT * FROM appointments WHERE patient_id = ?", (request.args["patient_id"],)
    ).fetchall()
    return jsonify([dict(r) for r in rows])

# database.py
def get_db():
    conn = sqlite3.connect("clinic.db")
    conn.execute("CREATE TABLE IF NOT EXISTS doctors (id INTEGER PRIMARY KEY, name TEXT)")
    conn.execute("INSERT OR IGNORE INTO doctors (id, name) VALUES (1, 'Dra. Exemplo')")
    return conn
```

```js
class ClinicApp {
  setupRoutes(app) {
    app.get('/appointments', (req, res) => {
      this.db.all('SELECT * FROM appointments WHERE patient_id = ?', [req.query.patientId], (err, rows) => res.json(rows));
    });
  }
}
```

**Depois**

```python
# src/models/appointment_model.py
from src.database import get_connection, transaction

STATUS_SCHEDULED = "scheduled"
PUBLIC_FIELDS = ("id", "patient_id", "doctor_id", "starts_at", "status")

def to_public(row):
    return {field: row[field] for field in PUBLIC_FIELDS}

def list_by_patient(patient_id):
    return get_connection().execute(
        "SELECT id, patient_id, doctor_id, starts_at, status FROM appointments WHERE patient_id = ?",
        (patient_id,),
    ).fetchall()

def create(patient_id, doctor_id, price, starts_at=None):
    with transaction() as conn:
        cur = conn.execute(
            "INSERT INTO appointments (patient_id, doctor_id, price, starts_at, status) VALUES (?, ?, ?, ?, ?)",
            (patient_id, doctor_id, price, starts_at, STATUS_SCHEDULED),
        )
    return cur.lastrowid
```

```python
# src/database.py (trecho: schema e seed, chamados por init_app)
SCHEMA = """
CREATE TABLE IF NOT EXISTS doctors (id INTEGER PRIMARY KEY, name TEXT NOT NULL, price REAL NOT NULL,
    free_slots INTEGER NOT NULL);
CREATE TABLE IF NOT EXISTS appointments (id INTEGER PRIMARY KEY, patient_id INTEGER NOT NULL REFERENCES patients(id),
    doctor_id INTEGER NOT NULL REFERENCES doctors(id), starts_at TEXT, price REAL,
    status TEXT NOT NULL DEFAULT 'scheduled');
"""

def create_schema(conn):
    conn.executescript(SCHEMA)

def seed_if_empty(conn):
    if conn.execute("SELECT COUNT(*) FROM doctors").fetchone()[0] == 0:
        with transaction():
            conn.executemany(
                "INSERT INTO doctors (name, price, free_slots) VALUES (?, ?, ?)",
                [("Dra. Exemplo", 200.0, 1), ("Dr. Modelo", 150.0, 3)],
            )
```

```js
// src/models/appointment.model.js
const STATUS = Object.freeze({ SCHEDULED: 'scheduled', DONE: 'done', CANCELLED: 'cancelled' });

class AppointmentModel {
  constructor(db) {
    this.db = db;
  }

  listByPatient(patientId) {
    return this.db.all(
      'SELECT id, patient_id, doctor_id, starts_at, status FROM appointments WHERE patient_id = ?',
      [patientId],
    );
  }

  async create(patientId, doctorId, startsAt = null) {
    const { lastID } = await this.db.run(
      'INSERT INTO appointments (patient_id, doctor_id, starts_at, status) VALUES (?, ?, ?, ?)',
      [patientId, doctorId, startsAt, STATUS.SCHEDULED],
    );
    return lastID;
  }
}

module.exports = { AppointmentModel, STATUS };
```

**Armadilhas**
- O model não conhece HTTP: devolve `None`/`null` ou lança um erro de `errors`, e o controller decide a resposta.
- Mantenha a ordem e os campos da resposta original: sem `ORDER BY` novo que mude a ordem, sem campo novo.
- `sqlite3.Row` não é serializável direto: passe pelo `to_public` antes do `jsonify`.
- Flask-SQLAlchemy: as classes `db.Model` já são o model; extrair é trazer as consultas das rotas para métodos de classe (`Appointment.list_by_patient`) com `db.session.execute(db.select(...))`.

**Confira:** V3 com zero ocorrências em controllers e routes; DDL e inserts de seed só no módulo de banco; V2 com zero nos models.

### T08 · Queries parametrizadas

**Resolve:** SEC-01.

**Passos**
1. Em cada linha do finding, troque todo valor montado na string por placeholder do driver (`?` no `sqlite3`, `%s` no `psycopg2` e no `pymysql`, `$1` no `pg`, `:nome` no `text()` do SQLAlchemy), com os valores num argumento separado. Vale também para valores que já chegam inteiros.
2. `LIKE`: o `%` vai no valor, não na SQL.
3. Identificador (coluna de ordenação, direção) não é parametrizável: o cliente escolhe uma chave e o código escolhe a query fixa correspondente.
4. Lista variável (`IN`): gere só os `?` (`", ".join("?" * len(ids))`) e passe os valores. É a única montagem de SQL aceitável; o sinal do SEC-01 casa com ela, e a leitura confirma que a string só recebe placeholders.
5. Rota que executa SQL recebido do cliente não tem versão parametrizada: troque por operações fixas ou remova a rota (T21), com `Contract`.

**Antes**

```python
cur.execute("SELECT id, name FROM patients WHERE email = '" + email + "'")
cur.execute(f"SELECT id, name FROM patients WHERE name LIKE '%{term}%' ORDER BY {sort}")
```

```js
db.all(`SELECT id, name FROM patients WHERE name LIKE '%${req.query.q}%'`, cb);
db.run("UPDATE patients SET name = '" + req.body.name + "' WHERE id = " + req.params.id, cb);
```

**Depois**

```python
# src/models/patient_model.py (trecho)
SEARCH_BY_SORT = {  # identificador não vira parâmetro: cada ordenação é uma query fixa
    "name": "SELECT id, name, email, role FROM patients WHERE name LIKE ? ORDER BY name",
    "created": "SELECT id, name, email, role FROM patients WHERE name LIKE ? ORDER BY created_at",
}

def find_by_email(email):
    return get_connection().execute(
        "SELECT id, name, email, role FROM patients WHERE email = ?", (email,)
    ).fetchone()

def search(term, sort="name"):
    query = SEARCH_BY_SORT.get(sort, SEARCH_BY_SORT["name"])
    return get_connection().execute(query, (f"%{term}%",)).fetchall()
```

```python
# Flask-SQLAlchemy: filtros do ORM já são parâmetros; SQL textual usa text() com nome
db.session.execute(text("SELECT id FROM patient WHERE email = :email"), {"email": email})
```

```js
// src/models/patient.model.js (trecho)
search(term) {
  return this.db.all('SELECT id, name, email, role FROM patients WHERE name LIKE ?', [`%${term}%`]);
}

rename(id, name) {
  return this.db.run('UPDATE patients SET name = ? WHERE id = ?', [name, id]);
}
```

**Armadilhas**
- `"... %s" % x` é interpolação (finding); `execute("... %s", (x,))` é parâmetro (correto).
- Tupla de um elemento precisa da vírgula: `(email,)`.
- Placeholder não funciona em DDL nem em `PRAGMA`; esses comandos ficam fixos no módulo de banco.

**Confira:** sinais do SEC-01 com zero ocorrências em toda a raiz de código, exceto as linhas de `IN` lidas e confirmadas.

### T09 · Serialização com lista de campos permitidos

**Resolve:** SEC-04 (e logs mascarados).

**Passos**
1. Em cada model, declare os campos públicos e serialize só eles; nunca `dict(row)`, `__dict__` ou o resultado de um `SELECT *` devolvido como está.
2. Siga cada rota do finding até a resposta e troque pelo serializador. Campo removido (senha, hash, segredo) entra no `Contract`.
3. Resposta de diagnóstico (health, debug) fica com o status e o que não é sensível, sem configuração interna.
4. Log com cartão, token ou senha passa a usar máscara (últimos 4 dígitos) ou deixa de citar o valor.

**Antes**

```python
def to_dict(self):
    return {"id": self.id, "name": self.name, "email": self.email, "password": self.password}

@app.get("/health")
def health():
    return {"status": "ok", "db": DB_PATH, "secret_key": app.config["SECRET_KEY"]}
```

```js
db.get('SELECT * FROM patients WHERE id = ?', [id], (err, row) => res.json(row));
console.log(`Cobrando cartão ${cardNumber}`);
```

**Depois**

```python
# src/models/patient_model.py (trecho)
PUBLIC_FIELDS = ("id", "name", "email", "role")

def to_public(row):
    return {field: row[field] for field in PUBLIC_FIELDS}

# Flask-SQLAlchemy: src/models/patient.py (trecho)
class Patient(db.Model):
    PUBLIC_FIELDS = ("id", "name", "email", "role")

    def to_dict(self):
        return {field: getattr(self, field) for field in self.PUBLIC_FIELDS}

# src/controllers/health_controller.py (trecho)
def health(self):
    return jsonify({"status": "ok"})
```

```js
// src/models/patient.model.js (trecho)
const PUBLIC_FIELDS = ['id', 'name', 'email', 'role'];
const toPublic = (row) => Object.fromEntries(PUBLIC_FIELDS.map((f) => [f, row[f]]));

// src/utils/mask.js
const maskCard = (cardNumber) => `****${String(cardNumber).slice(-4)}`;

// uso, com o logger do composition root
logger.info(`Cobrança de ${amount} no cartão ${maskCard(cardNumber)}: ${approved}`);
```

**Armadilhas**
- Os campos que ficam mantêm nome e tipo (contrato).
- Quem precisa do campo sensível internamente (o login precisa do hash) usa uma consulta própria, nunca o serializador público.
- A consulta seleciona todos os campos públicos; objetos aninhados (paciente dentro da consulta) usam o mesmo serializador.

**Confira:** sinais do SEC-04 com zero ocorrências em respostas e logs; cada rota listada no finding, chamada, não devolve o campo.

### T10 · N+1 para JOIN ou eager loading

**Resolve:** PRF-01.

**Passos**
1. Identifique a lista principal e a consulta repetida dentro do laço.
2. SQL cru: relação N:1 (cada consulta tem um médico) vira `JOIN`; relação 1:N (cada médico tem várias consultas) vira duas queries, a principal e a dos filhos de todos os pais, agrupadas em memória pela chave.
3. ORM: eager loading (`selectinload` ou `joinedload` no SQLAlchemy, `include` no Sequelize e no Prisma).
4. Preserve a resposta: mesmos campos, mesmo aninhamento, mesma ordem e pais sem filhos ainda presentes (`LEFT JOIN`, lista vazia).

**Antes**

```python
appointments = db.execute("SELECT id, doctor_id, starts_at FROM appointments").fetchall()
for a in appointments:
    doctor = db.execute("SELECT name FROM doctors WHERE id = ?", (a["doctor_id"],)).fetchone()

for patient in Patient.query.all():
    data.append({**patient.to_dict(), "appointments": [a.to_dict() for a in patient.appointments]})
```

```js
const doctors = await db.all('SELECT id, name FROM doctors');
for (const d of doctors) {
  d.appointments = await db.all('SELECT id, starts_at FROM appointments WHERE doctor_id = ?', [d.id]);
}
```

**Depois**

```python
# src/models/appointment_model.py (trecho)
WITH_DOCTOR_FIELDS = ("id", "doctor_id", "starts_at", "doctor_name")

def list_with_doctor():
    rows = get_connection().execute(
        "SELECT a.id, a.doctor_id, a.starts_at, d.name AS doctor_name"
        " FROM appointments a LEFT JOIN doctors d ON d.id = a.doctor_id"
        " ORDER BY a.id"  # a ordem da consulta original
    ).fetchall()
    return [{field: row[field] for field in WITH_DOCTOR_FIELDS} for row in rows]

# Flask-SQLAlchemy: src/models/patient.py (trecho)
from sqlalchemy.orm import selectinload

@classmethod
def list_with_appointments(cls):
    stmt = db.select(cls).options(selectinload(cls.appointments)).order_by(cls.id)
    return db.session.execute(stmt).scalars().all()
```

```js
// src/models/doctor.model.js (trecho): 2 queries, qualquer que seja o número de médicos
async listWithAppointments() {
  const doctors = await this.db.all('SELECT id, name FROM doctors ORDER BY id');
  const appointments = await this.db.all(
    'SELECT id, doctor_id, starts_at FROM appointments WHERE doctor_id IN (SELECT id FROM doctors) ORDER BY id',
  );
  const byDoctor = new Map(doctors.map((d) => [d.id, []]));
  appointments.forEach((a) => byDoctor.get(a.doctor_id).push({ id: a.id, starts_at: a.starts_at }));
  return doctors.map((d) => ({ ...d, appointments: byDoctor.get(d.id) }));
}
```

**Armadilhas**
- O `JOIN` pode mudar a ordem: fixe com `ORDER BY` a ordem que a consulta original devolvia (em geral, a chave primária).
- Quando a lista principal é filtrada, a query dos filhos repete o mesmo filtro (na subconsulta ou com `IN` de placeholders).
- `INNER JOIN` some com os pais sem filhos; use `LEFT JOIN` quando o original os mostrava.

**Confira:** nenhuma consulta dentro de laço (sinais do PRF-01 com `-A 8`); a rota devolve o mesmo JSON da linha de base para os mesmos dados.

### T11 · Agregação no banco e paginação opcional

**Resolve:** PRF-02.

**Passos**
1. Contagem, soma e média calculadas em laço sobre todos os registros viram `COUNT`, `SUM` e `AVG` com `GROUP BY` no model, com a mesma saída, inclusive as chaves com zero que o `GROUP BY` não devolve.
2. Listagem de tabela que cresce aceita `page` e `per_page` opcionais; sem eles, a resposta é a de antes. `per_page` tem limite máximo, vindo do config.
3. A regra da contagem (operador, status, fuso da data) continua a do original.

**Antes**

```python
appointments = Appointment.query.all()
summary = {
    "total": len(appointments),
    "done": len([a for a in appointments if a.status == "done"]),
    "cancelled": len([a for a in appointments if a.status == "cancelled"]),
}
```

```js
db.all('SELECT * FROM payments', [], (err, rows) => {
  res.json({ count: rows.length, revenue: rows.reduce((s, p) => s + p.amount, 0) });
});
```

**Depois**

```python
# src/models/appointment.py (trecho)
class Appointment(db.Model):
    STATUSES = ("scheduled", "done", "cancelled")

    @classmethod
    def count_by_status(cls):
        rows = db.session.execute(
            db.select(cls.status, db.func.count(cls.id)).group_by(cls.status)
        ).all()
        counts = {status: 0 for status in cls.STATUSES}  # o GROUP BY omite status sem registros
        counts.update({status: total for status, total in rows})
        return counts

    @classmethod
    def list_page(cls, page, per_page):
        stmt = db.select(cls).order_by(cls.id).limit(per_page).offset((page - 1) * per_page)
        return db.session.execute(stmt).scalars().all()
```

```python
# src/controllers/report_controller.py (trecho)
def summary(self):
    counts = Appointment.count_by_status()
    return jsonify({"total": sum(counts.values()), "done": counts["done"], "cancelled": counts["cancelled"]})

# src/controllers/appointment_controller.py (trecho): limites recebidos do config pelo construtor
def list_appointments(self):
    page = request.args.get("page", type=int)
    if page is None:  # sem paginação: a resposta original
        return jsonify([a.to_dict() for a in Appointment.list_all()])
    per_page = min(request.args.get("per_page", self.default_per_page, type=int), self.max_per_page)
    return jsonify([a.to_dict() for a in Appointment.list_page(max(page, 1), max(per_page, 1))])
```

```js
// src/models/payment.model.js (trecho)
summary() {
  return this.db.get('SELECT COUNT(*) AS count, COALESCE(SUM(amount), 0) AS revenue FROM payments');
}
```

**Armadilhas**
- `SUM` de tabela vazia é `NULL`: `COALESCE(..., 0)` mantém o zero que o laço devolvia.
- Paginação sem `ORDER BY` é instável entre páginas.
- Data guardada como texto no SQLite: compare no mesmo formato que o original comparava.

**Confira:** sinais do PRF-02 com zero ocorrências (`len(...all())`, `rows.length`, `reduce` sobre resultado de consulta); o mesmo JSON da linha de base para os mesmos dados.

### T12 · Extrair controller e service

**Resolve:** ARC-01, ARC-02.

**Passos**
1. Em cada handler do inventário, separe quatro partes: entrada (ler e validar o request), regra (cálculo, decisão, orquestração), dados (SQL ou ORM) e resposta (status e corpo).
2. Entrada e resposta vão para o método do controller do domínio; dados, para o model (T07); regra, para um service quando atende a um critério da `mvc-guidelines.md`, seção 3.4 (várias entidades, integração externa, reuso). Regra da própria entidade fica no model, e o controller chama o model direto.
3. O controller lança exceções de `errors`, nunca monta resposta de erro (T03).
4. As rotas apontam para os métodos do controller pela fábrica do domínio (T14).
5. God Class: siga a `mvc-guidelines.md`, seção 9.2; a classe é removida no fim.

**Antes**

```python
@app.route("/appointments", methods=["POST"])
def create_appointment():
    data = request.get_json()
    doctor = db.execute("SELECT id, price, free_slots FROM doctors WHERE id = ?", (data["doctor_id"],)).fetchone()
    if doctor["free_slots"] <= 0:
        return jsonify({"error": "Sem horários disponíveis"}), 409
    price = doctor["price"] * 0.8 if data.get("insurance") else doctor["price"]
    cur = db.execute("INSERT INTO appointments (patient_id, doctor_id, price) VALUES (?, ?, ?)",
                     (data["patient_id"], doctor["id"], price))
    db.execute("UPDATE doctors SET free_slots = free_slots - 1 WHERE id = ?", (doctor["id"],))
    db.commit()
    smtplib.SMTP("smtp.clinica.example").sendmail("clinica@example.com", data["email"], "Agendado")
    return jsonify({"id": cur.lastrowid, "price": price}), 201
```

```js
app.post('/appointments', (req, res) => {
  const { doctorId, patientId, cardNumber } = req.body;
  // consulta o médico, cobra o cartão, grava consulta e pagamento e responde, tudo aqui dentro
});
```

**Depois**

```python
# src/controllers/appointment_controller.py
from flask import jsonify, request
from src.models import appointment_model
from src.validators import parse_int, require_fields, require_object

class AppointmentController:
    def __init__(self, scheduling):
        self.scheduling = scheduling

    def list_appointments(self):
        patient_id = parse_int(request.args.get("patient_id"), "patient_id")
        rows = appointment_model.list_by_patient(patient_id)
        return jsonify([appointment_model.to_public(row) for row in rows])

    def create_appointment(self):
        data = require_object(request.get_json(silent=True))
        require_fields(data, "patient_id", "doctor_id")
        appointment = self.scheduling.schedule(
            patient_id=parse_int(data["patient_id"], "patient_id"),
            doctor_id=parse_int(data["doctor_id"], "doctor_id"),
            insurance=bool(data.get("insurance")),
            email=data.get("email"),  # o mesmo campo que o handler original lia
        )
        return jsonify(appointment), 201
```

```python
# src/services/scheduling_service.py
import logging
from src.database import transaction
from src.errors import ConflictError, NotFoundError
from src.models import appointment_model, doctor_model, patient_model, payment_model

logger = logging.getLogger(__name__)

class SchedulingService:
    def __init__(self, notifier):
        self.notifier = notifier

    def schedule(self, patient_id, doctor_id, insurance, email=None):
        doctor = doctor_model.find_by_id(doctor_id)
        if doctor is None:
            raise NotFoundError("Médico não encontrado")
        price = doctor_model.price_for(doctor, insurance)  # regra da entidade, no model
        with transaction():  # T18: vaga, consulta e pagamento, tudo ou nada
            if not doctor_model.take_slot(doctor_id):
                raise ConflictError("Sem horários disponíveis")
            appointment_id = appointment_model.create(patient_id, doctor_id, price)
            payment_model.create(appointment_id, price)
        logger.info("Consulta %s agendada", appointment_id)
        if email:
            self.notifier.send(email, "Consulta agendada", f"Consulta {appointment_id} confirmada")
        return {"id": appointment_id, "price": price}
```

```python
# src/models/doctor_model.py
from src.database import get_connection, transaction

INSURED_PRICE_FACTOR = 0.8  # mesma conta do original: price * 0.8

def find_by_id(doctor_id):
    return get_connection().execute(
        "SELECT id, name, price, free_slots FROM doctors WHERE id = ?", (doctor_id,)
    ).fetchone()

def price_for(doctor, insurance):
    return doctor["price"] * INSURED_PRICE_FACTOR if insurance else doctor["price"]

def take_slot(doctor_id):
    with transaction() as conn:
        cur = conn.execute(
            "UPDATE doctors SET free_slots = free_slots - 1 WHERE id = ? AND free_slots > 0", (doctor_id,)
        )
    return cur.rowcount == 1
```

```js
// src/controllers/appointment.controller.js
const { parseInteger, requireObject } = require('../validators');

class AppointmentController {
  constructor({ scheduling, appointments }) {
    this.scheduling = scheduling;
    this.appointments = appointments;
  }

  list = async (req, res) => {  // arrow: o método pode ser passado ao router sem bind
    const patientId = parseInteger(req.query.patientId, 'patientId');
    res.status(200).json(await this.appointments.listByPatient(patientId));
  };

  create = async (req, res) => {
    const { doctorId, patientId, cardNumber } = requireObject(req.body);  // os campos que o handler original lia
    const result = await this.scheduling.schedule({
      doctorId: parseInteger(doctorId, 'doctorId'),
      patientId: parseInteger(patientId, 'patientId'),
      cardNumber,
    });
    res.status(201).json(result);
  };
}

module.exports = { AppointmentController };
```

O service JS correspondente é o do T05.

**Armadilhas**
- Service que só repassa a chamada ao model é camada vazia: o controller chama o model.
- O controller lê do body os mesmos campos, com os mesmos nomes, e responde com o mesmo status do original.
- Flask: métodos registrados no mesmo Blueprint precisam de nomes únicos. Express: métodos como arrow functions mantêm o `this` ao serem passados ao router.

**Confira:** V3 e V5 com zero ocorrências em controllers; V2 com zero em services; nenhum laço de soma, desconto ou contagem em controller (sinais do ARC-02); cada rota do inventário aponta para um método de controller.

### T13 · Validação de entrada na borda

**Resolve:** QLT-01.

**Passos**
1. No controller, antes de chamar service ou model: body presente e objeto, campos obrigatórios presentes, tipos convertidos com tratamento (inteiro, número, data), formatos e faixas (email, valor positivo, status de uma lista do model).
2. Entrada inválida lança `ValidationError` com o status que o original usava para isso (normalmente 400) e, onde o original já validava, a mesma mensagem.
3. Atualização aceita só a lista de campos editáveis; o resto é ignorado (ou rejeitado, se o original rejeitava). Nada de `setattr` em laço, `Object.assign(obj, req.body)` ou `...req.body`.
4. Regra usada por dois controllers vai para o módulo `validators`. Biblioteca de validação só se já estiver declarada e em uso no projeto.

**Antes**

```python
data = request.get_json()
price = float(data["price"])          # body ausente ou "abc": 500
for key, value in data.items():
    setattr(doctor, key, value)       # o cliente altera qualquer coluna
```

```js
const slots = parseInt(req.body.slots);   // NaN segue para o banco
Object.assign(doctor, req.body);
```

**Depois**

```python
# src/validators.py
from src.errors import ValidationError

def require_object(data):
    if not isinstance(data, dict):
        raise ValidationError("Corpo JSON obrigatório")
    return data

def require_fields(data, *fields):
    missing = [field for field in fields if data.get(field) in (None, "")]
    if missing:
        raise ValidationError("Campos obrigatórios: " + ", ".join(missing))

def parse_int(value, field, minimum=None):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise ValidationError(f"{field} deve ser um número inteiro") from None
    if minimum is not None and number < minimum:
        raise ValidationError(f"{field} deve ser maior ou igual a {minimum}")
    return number
```

```python
# src/controllers/doctor_controller.py (trecho)
EDITABLE_FIELDS = ("name", "price", "free_slots")

def update_doctor(self, doctor_id):
    data = require_object(request.get_json(silent=True))
    changes = {field: data[field] for field in EDITABLE_FIELDS if field in data}
    if "free_slots" in changes:
        changes["free_slots"] = parse_int(changes["free_slots"], "free_slots", minimum=0)
    return jsonify(doctor_model.to_public(doctor_model.update(doctor_id, changes)))
```

```js
// src/validators.js
const { ValidationError } = require('./errors');

function requireObject(body) {
  if (!body || typeof body !== 'object' || Array.isArray(body)) throw new ValidationError('Corpo JSON obrigatório');
  return body;
}

function parseInteger(value, field, { min } = {}) {
  const number = Number(value);
  if (value === undefined || value === null || value === '' || !Number.isInteger(number)) {
    throw new ValidationError(`${field} deve ser um número inteiro`);
  }
  if (min !== undefined && number < min) throw new ValidationError(`${field} deve ser maior ou igual a ${min}`);
  return number;
}

const pick = (source, fields) => Object.fromEntries(fields.filter((f) => f in source).map((f) => [f, source[f]]));

module.exports = { requireObject, parseInteger, pick };
```

**Armadilhas**
- Entrada que antes gerava 500 e agora gera 400 é melhoria; entrada que antes era aceita e agora é recusada é quebra de contrato: só com `Contract` no relatório.
- `request.get_json(silent=True)` devolve `None` para body ausente ou JSON inválido, e o `require_object` transforma isso em 400.
- Campo de privilégio (`role`, `is_admin`) não é caso de validação, é SEC-03 (T19).
- No model, a atualização parcial usa uma query fixa (`SET name = COALESCE(?, name), price = COALESCE(?, price) WHERE id = ?`); montar o `SET` a partir das chaves recebidas recria o SEC-01.

**Confira:** toda leitura de `request.get_json`/`req.body` nos controllers passa pela validação; sinais de atribuição em massa do QLT-01 com zero ocorrências; body ausente e tipo errado respondem 400, não 500.

### T14 · Rotas por domínio (Blueprint / Router) com middlewares

**Resolve:** ARC-08.

**Passos**
1. Agrupe as rotas do inventário por domínio (prefixo) e crie uma fábrica de rotas por domínio (`mvc-guidelines.md`, seções 3.6 e 8).
2. Cada rota mantém caminho, método e conversores do original; a fábrica só liga caminho, middlewares e método do controller.
3. Checagem repetida no início dos handlers (autenticação, parse de JSON, `try`) vira middleware aplicado na fábrica ou no composition root.
4. Express: `express.json()` antes das rotas, handler de erro depois de todas.
5. Rotas administrativas espalhadas vão para um domínio `admin`, com a autenticação aplicada ao grupo (T19).

**Antes**

```python
app.add_url_rule("/doctors", "list_doctors", controllers.list_doctors)
app.add_url_rule("/doctors/<int:doctor_id>", "get_doctor", controllers.get_doctor)
app.add_url_rule("/admin/reset", "reset", controllers.reset, methods=["POST"])
app.add_url_rule("/admin/report", "report", controllers.report)
```

```js
class ClinicApp {
  setupRoutes(app) {
    app.use((err, req, res, next) => res.status(500).send('erro'));  // antes das rotas: nunca alcançado
    app.get('/admin/report', (req, res) => { /* ... */ });
    app.use(express.json());                                           // depois das rotas
  }
}
```

**Depois**

```python
# src/routes/admin_routes.py
from flask import Blueprint

def create_admin_routes(controller, require_admin):
    bp = Blueprint("admin", __name__)
    bp.post("/admin/reset")(require_admin(controller.reset))
    bp.get("/admin/report")(require_admin(controller.report))
    return bp
```

```js
// src/routes/admin.routes.js
const express = require('express');
const asyncHandler = require('../middlewares/asyncHandler');

function createAdminRoutes(controller, requireAdmin) {
  const router = express.Router();
  router.use('/admin', requireAdmin);  // só o prefixo /admin: o router é montado na raiz
  router.post('/admin/reset', asyncHandler(controller.reset));
  router.get('/admin/report', asyncHandler(controller.report));
  return router;
}

module.exports = { createAdminRoutes };
```

**Armadilhas**
- Express: `router.use(middleware)` sem caminho, num router montado na raiz, roda para **toda** requisição que passa por ele, inclusive as de outros domínios registrados depois. Limite pelo prefixo ou aplique rota a rota.
- Flask: `url_prefix` muda o caminho de `"/"` e gera 308 (`mvc-guidelines.md`, seção 8.1); decorator de middleware sem `functools.wraps` faz todas as rotas protegidas colidirem no mesmo nome de endpoint.

**Confira:** V6 com zero ocorrências; sinais do ARC-08 com zero (`add_url_rule` em série, `setup_routes`); o número de rotas registradas é o do inventário.

### T15 · Consolidar duplicação em função ou método do model

**Resolve:** QLT-02.

**Passos**
1. Para cada grupo de cópias do finding, escolha a fonte única: regra da entidade, método do model; regra entre entidades, service; validação, `validators`; montagem de resposta, o serializador do model (T09).
2. Método que já existia e era ignorado passa a ser o usado, depois de conferido. Se as cópias divergem entre si, a versão certa é a que a linha de base mostra; registre a divergência no resumo.
3. Troque todas as cópias pela chamada e apague-as.

**Antes**

```python
# em três rotas diferentes, com Appointment.is_overdue() já definido no model
if a.starts_at < datetime.now() and a.status != "done":
    overdue.append(a)
```

```js
// o mesmo mapeamento em três handlers
res.json(rows.map((r) => ({ id: r.id, name: r.name, email: r.email, role: r.role })));
```

**Depois**

```python
# src/models/appointment.py (trecho)
STATUS_DONE = "done"

class Appointment(db.Model):
    def is_overdue(self):
        return self.starts_at < utc_now() and self.status != STATUS_DONE  # utc_now: T22

# nos três chamadores
overdue = [a for a in appointments if a.is_overdue()]
```

```js
// nos três handlers, com o toPublic do model (T09)
res.json(rows.map(toPublic));
```

**Armadilhas**
- Contagem feita com a regra consolidada sobre todos os registros continua sendo PRF-02: leve a contagem para o banco (T11).

**Confira:** a expressão característica da regra aparece uma vez no projeto (`output_mode: count`), na definição.

### T16 · Constantes nomeadas

**Resolve:** QLT-04.

**Passos**
1. Dê nome a cada valor de negócio do finding: constantes de domínio (status, papéis, faixas, fatores) no model da entidade; constantes técnicas (limites de paginação, timeouts) no config.
2. Lista de valores válidos vira uma constante (tupla, `Object.freeze`) usada pela validação e pela regra.
3. Constante que já existia e era ignorada passa a ser a usada; o literal repetido some.

**Antes**

```python
if total > 500:
    price = total * 0.9
if patient["role"] not in ["admin", "doctor"]:
    raise ForbiddenError("Acesso negado")
```

```js
if (attempts > 5) lockAccount(patient);
const status = approved ? 'PAID' : 'DENIED';
```

**Depois**

```python
# src/models/appointment_model.py (trecho)
PACKAGE_THRESHOLD = 500     # acima disso, o pacote de consultas tem desconto
PACKAGE_PRICE_FACTOR = 0.9  # mesma conta do original: total * 0.9

if total > PACKAGE_THRESHOLD:
    price = total * PACKAGE_PRICE_FACTOR

# src/models/patient_model.py (trecho)
ROLE_ADMIN = "admin"
ROLE_DOCTOR = "doctor"
STAFF_ROLES = (ROLE_ADMIN, ROLE_DOCTOR)
```

```js
// src/models/patient.model.js (trecho)
const MAX_LOGIN_ATTEMPTS = 5;

// src/models/payment.model.js (trecho)
const PAYMENT_STATUS = Object.freeze({ PAID: 'PAID', DENIED: 'DENIED' });
const status = approved ? PAYMENT_STATUS.PAID : PAYMENT_STATUS.DENIED;
```

**Armadilhas**
- Mantenha a expressão aritmética do original: `total * 0.9` vira `total * PACKAGE_PRICE_FACTOR`, não `total * (1 - DISCOUNT)`; em ponto flutuante, contas equivalentes podem dar resultados diferentes.
- Os valores das strings que saem na resposta não mudam (contrato).

**Confira:** sinais do QLT-04 com zero ocorrências fora das definições.

### T17 · Isolar integração externa atrás de uma interface

**Resolve:** SEC-06, ARC-04.

**Passos**
1. Defina a interface mínima que o domínio usa: `charge(amount, card)`, `send(to, subject, body)`.
2. Implementação real em `services/`, com a credencial e a URL vindas do config e timeout em toda chamada.
3. Implementação de desenvolvimento e fábrica que escolhe pelo config, com as regras da `mvc-guidelines.md`, seção 9.3.
4. O service recebe a implementação no construtor, e a decisão some da rota.

**Antes**

```python
approved = data["card_number"].startswith("4")
status = "PAID" if approved else "DENIED"

class NotificationService:
    def send(self, to, body):
        smtp = smtplib.SMTP("smtp.clinica.example", 587)
        smtp.login("clinica", "senha-fixa")
        smtp.sendmail("clinica@example.com", to, body)
```

```js
const status = cardNumber.startsWith('4') ? 'PAID' : 'DENIED';
```

**Depois**

```python
# src/services/notifier.py
import smtplib
from email.message import EmailMessage
from urllib.parse import urlparse
from src.services.notifier_dev import DevNotifier

SMTP_TIMEOUT_SECONDS = 10

class SmtpNotifier:
    def __init__(self, smtp_url):
        url = urlparse(smtp_url)  # smtp://usuario:senha@host:587
        self.host, self.port = url.hostname, url.port or 587
        self.user, self.password = url.username, url.password

    def send(self, to, subject, body):
        message = EmailMessage()
        message["From"], message["To"], message["Subject"] = self.user or "no-reply@localhost", to, subject
        message.set_content(body)
        with smtplib.SMTP(self.host, self.port, timeout=SMTP_TIMEOUT_SECONDS) as smtp:
            smtp.starttls()
            if self.user:
                smtp.login(self.user, self.password)
            smtp.send_message(message)

def create_notifier(settings):
    if settings.smtp_url:
        return SmtpNotifier(settings.smtp_url)
    if settings.app_env == "production":
        raise RuntimeError("SMTP_URL é obrigatório com APP_ENV=production")
    return DevNotifier()
```

```python
# src/services/notifier_dev.py
import logging

logger = logging.getLogger(__name__)

class DevNotifier:
    """Notificador de desenvolvimento: registra no log em vez de enviar."""

    def __init__(self):
        logger.warning("SMTP_URL ausente: notificador de desenvolvimento ativo, nenhum email é enviado")

    def send(self, to, subject, body):
        logger.info("Email (dev): %s", subject)
```

```js
// src/services/payment.gateway.js
const { FakePaymentGateway } = require('./payment.gateway.fake');

const GATEWAY_TIMEOUT_MS = 10000;

class HttpPaymentGateway {
  constructor({ apiKey, baseUrl }) {
    Object.assign(this, { apiKey, baseUrl });
  }

  async charge(amount, cardNumber) {  // o contrato do provedor real vem da documentação dele
    const response = await fetch(`${this.baseUrl}/charges`, {
      method: 'POST',
      headers: { Authorization: `Bearer ${this.apiKey}`, 'Content-Type': 'application/json' },
      body: JSON.stringify({ amount, card: cardNumber }),
      signal: AbortSignal.timeout(GATEWAY_TIMEOUT_MS),
    });
    if (!response.ok) throw new Error(`Gateway respondeu ${response.status}`);
    return { approved: (await response.json()).approved === true };
  }
}

function createPaymentGateway(config, logger) {
  if (config.paymentApiKey) return new HttpPaymentGateway({ apiKey: config.paymentApiKey, baseUrl: config.paymentUrl });
  if (config.appEnv === 'production') throw new Error('PAYMENT_API_KEY é obrigatório com APP_ENV=production');
  return new FakePaymentGateway(logger);
}

module.exports = { createPaymentGateway };
```

```js
// src/services/payment.gateway.fake.js
// Gateway de desenvolvimento: reproduz a regra do original para a linha de base continuar comparável.
const APPROVED_PREFIX = '4';

class FakePaymentGateway {
  constructor(logger) {
    logger.warn('PAYMENT_API_KEY ausente: gateway de pagamento FAKE ativo, nenhuma cobrança é real');
  }

  async charge(amount, cardNumber) {
    return { approved: String(cardNumber).startsWith(APPROVED_PREFIX) };
  }
}

module.exports = { FakePaymentGateway };
```

**Armadilhas**
- A implementação de desenvolvimento não é a correção do SEC-06 por si: a correção é a decisão sair da rota e passar por uma interface que, em produção, só aceita a real.
- Credencial e dado de cartão nunca vão para o log (T09).
- A fábrica que cria o cliente real fica em `services/` e recebe o config por parâmetro; é a exceção prevista na V4.

**Confira:** sinais do SEC-06 com zero ocorrências fora do arquivo `fake`/`dev`; V4 com zero fora do composition root e das fábricas de adaptador; sem credencial, o boot registra o aviso; com `APP_ENV=production` e sem credencial, o boot falha.

### T18 · Transação explícita e integridade referencial

**Resolve:** ARC-06.

**Passos**
1. Toda operação de negócio com 2 ou mais escritas roda numa transação única, aberta no service com o helper do módulo de banco: tudo grava ou nada grava. Escrita simples, no model, usa o mesmo helper, que participa da transação externa quando há uma.
2. Verificação e escrita que dependem uma da outra (estoque, vagas, saldo) viram escrita condicional (`UPDATE ... WHERE free_slots > 0`), conferindo as linhas afetadas, dentro da mesma transação.
3. Remoção de pai: apague os filhos na mesma transação. Em tabela nova, `FOREIGN KEY ... ON DELETE CASCADE` no schema (no SQLite, com `PRAGMA foreign_keys = ON` em cada conexão); tabela existente não muda de DDL com `CREATE TABLE IF NOT EXISTS`, então a cascata fica no service.
4. ORM: `commit` no fim do service, `rollback` no erro; `relationship(..., cascade="all, delete-orphan")` para filhos.

**Antes**

```python
cur.execute("INSERT INTO appointments (patient_id, doctor_id) VALUES (?, ?)", (patient_id, doctor_id))
cur.execute("INSERT INTO payments (appointment_id, amount) VALUES (?, ?)", (cur.lastrowid, price))
conn.commit()  # um erro no segundo insert deixa a consulta sem pagamento

def delete_patient(patient_id):
    conn.execute("DELETE FROM patients WHERE id = ?", (patient_id,))  # consultas e pagamentos ficam órfãos
    conn.commit()
```

```js
db.run('DELETE FROM patients WHERE id = ?', [id], () => res.send('ok'));
```

**Depois**

```python
# src/database.py (trecho)
from contextlib import contextmanager

@contextmanager
def transaction():
    """Agrupa escritas numa transação; chamada dentro de outra, participa dela."""
    conn = get_connection()
    if conn.in_transaction:
        yield conn
        return
    conn.execute("BEGIN")
    try:
        yield conn
    except BaseException:
        conn.rollback()
        raise
    conn.commit()
```

```python
# src/services/scheduling_service.py (trecho)
def delete_patient(self, patient_id):
    with transaction():  # filhos e pai na mesma transação
        payment_model.delete_by_patient(patient_id)
        appointment_model.delete_by_patient(patient_id)
        if not patient_model.delete(patient_id):
            raise NotFoundError("Paciente não encontrado")

# src/models/payment_model.py (trecho)
def delete_by_patient(patient_id):
    with transaction() as conn:
        conn.execute(
            "DELETE FROM payments WHERE appointment_id IN (SELECT id FROM appointments WHERE patient_id = ?)",
            (patient_id,),
        )
```

```python
# Flask-SQLAlchemy: src/services/scheduling_service.py (trecho)
def delete_patient(self, patient_id):
    patient = db.session.get(Patient, patient_id)
    if patient is None:
        raise NotFoundError("Paciente não encontrado")
    try:
        db.session.delete(patient)  # cascade="all, delete-orphan" leva as consultas
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
```

```js
// src/database.js (trecho: dentro de openDatabase, T05)
db.transaction = async (work) => {
  await db.run('BEGIN');
  try {
    const result = await work();
    await db.run('COMMIT');
    return result;
  } catch (err) {
    await db.run('ROLLBACK');
    throw err;
  }
};

// src/models/patient.model.js (trecho)
remove(patientId) {
  return this.db.transaction(async () => {
    await this.db.run('DELETE FROM payments WHERE appointment_id IN (SELECT id FROM appointments WHERE patient_id = ?)', [patientId]);
    await this.db.run('DELETE FROM appointments WHERE patient_id = ?', [patientId]);
    const { changes } = await this.db.run('DELETE FROM patients WHERE id = ?', [patientId]);
    return changes === 1;
  });
}
```

O fluxo de agendamento com transação está no T05 (JS) e no T12 (Python).

**Armadilhas**
- Python `sqlite3`: um `commit()` no meio (num model chamado pelo service) encerra a transação externa. Todas as escritas passam pelo helper `transaction()`, que só faz commit no nível mais externo.
- Express com conexão única: o helper serializa as escritas do fluxo, mas duas transações simultâneas na mesma conexão colidem (`cannot start a transaction within a transaction`). Para uma API de um processo com SQLite basta; registre a limitação no resumo se houver fluxo concorrente.
- Ligar `PRAGMA foreign_keys` num banco existente faz falhar a inserção de órfãos que o original aceitava: confira se a linha de base depende disso.

**Confira:** toda função de service com 2 ou mais escritas está dentro de uma transação; nenhum `commit()` fora do helper; a remoção do pai não deixa filhos (conte as linhas filhas depois de remover um registro da própria linha de base).

### T19 · Middleware de autenticação e autorização

**Resolve:** SEC-03.

**Passos**
1. Liste as rotas do finding (destrutivas, administrativas, que alteram dados de terceiros) e escolha o mecanismo pela `mvc-guidelines.md`, seção 7: token assinado, se o projeto já emite token no login; `ADMIN_TOKEN` do ambiente, se não emite.
2. Escreva o middleware em `middlewares/auth` e aplique-o na fábrica de rotas, rota a rota ou no grupo.
3. Fail closed: sem token configurado, toda rota protegida recusa.
4. Cadastro e atualização ignoram `role`/`is_admin` vindos do body; papel só muda por rota administrativa protegida ou pelo seed.
5. Token previsível (`"token-" + id`) vira token assinado, com expiração, mantendo o nome do campo na resposta do login.
6. Cada rota protegida vai no `Contract` do finding, e a variável no `How to run` do resumo.

**Antes**

```python
@app.route("/admin/reset", methods=["POST"])
def reset():
    db.executescript("DELETE FROM appointments; DELETE FROM patients;")
    return jsonify({"ok": True})

@app.post("/login")
def login():
    # ...
    return jsonify({"token": "token-" + str(user["id"])})  # previsível e nunca validado

@app.post("/patients")
def register():
    data = request.get_json()
    create_patient(data["name"], data["email"], data["password"], data.get("role", "patient"))
```

```js
app.delete('/patients/:id', (req, res) => {
  db.run('DELETE FROM patients WHERE id = ?', [req.params.id], () => res.send('ok'));
});
```

**Depois**

```python
# src/middlewares/auth.py
import functools
import hmac
from flask import g, request
from src.errors import ForbiddenError, UnauthorizedError

def bearer_token():
    scheme, _, token = request.headers.get("Authorization", "").partition(" ")
    return token.strip() if scheme.lower() == "bearer" else ""

def make_require_admin(admin_token):
    def require_admin(view):
        @functools.wraps(view)  # preserva o nome: o Flask usa como endpoint
        def wrapper(*args, **kwargs):
            token = bearer_token()
            if not token:
                raise UnauthorizedError("Autenticação obrigatória")
            if not admin_token:  # fail closed: sem token configurado, ninguém entra
                raise ForbiddenError("Acesso administrativo não configurado")
            if not hmac.compare_digest(token.encode(), admin_token.encode()):
                raise UnauthorizedError("Token inválido")
            return view(*args, **kwargs)
        return wrapper
    return require_admin

def make_require_role(tokens, *roles):  # quando o projeto emite token no login
    def decorator(view):
        @functools.wraps(view)
        def wrapper(*args, **kwargs):
            claims = tokens.verify(bearer_token())
            if claims is None:
                raise UnauthorizedError("Token inválido ou ausente")
            if roles and claims["role"] not in roles:
                raise ForbiddenError("Acesso negado")
            g.current_user = claims
            return view(*args, **kwargs)
        return wrapper
    return decorator
```

```python
# src/services/token_service.py: assinatura com o itsdangerous, que já vem com o Flask
from itsdangerous import BadSignature, URLSafeTimedSerializer

TOKEN_MAX_AGE_SECONDS = 8 * 3600

class TokenService:
    def __init__(self, secret_key):
        self.serializer = URLSafeTimedSerializer(secret_key, salt="auth-token")

    def issue(self, user):
        return self.serializer.dumps({"id": user["id"], "role": user["role"]})

    def verify(self, token):
        try:
            return self.serializer.loads(token, max_age=TOKEN_MAX_AGE_SECONDS)
        except BadSignature:  # inclui o token expirado
            return None
```

```python
# src/controllers/patient_controller.py (trecho)
def register(self):
    data = require_object(request.get_json(silent=True))
    require_fields(data, "name", "email", "password")
    patient = patient_model.create(data["name"], data["email"], data["password"])  # role do body é ignorado
    return jsonify(patient_model.to_public(patient)), 201

def login(self):
    data = require_object(request.get_json(silent=True))
    require_fields(data, "email", "password")
    patient = patient_model.authenticate(data["email"], data["password"])  # T20
    if patient is None:
        raise UnauthorizedError("Credenciais inválidas")
    return jsonify({"token": self.tokens.issue(patient), **patient_model.to_public(patient)})
```

```js
// src/middlewares/auth.js
const crypto = require('crypto');
const { ForbiddenError, UnauthorizedError } = require('../errors');

function requireAdmin(adminToken) {
  return (req, res, next) => {
    const [scheme, token] = (req.get('Authorization') || '').split(' ');
    if (!token || scheme.toLowerCase() !== 'bearer') return next(new UnauthorizedError('Autenticação obrigatória'));
    if (!adminToken) return next(new ForbiddenError('Acesso administrativo não configurado'));  // fail closed
    const given = Buffer.from(token);
    const expected = Buffer.from(adminToken);
    if (given.length !== expected.length || !crypto.timingSafeEqual(given, expected)) {
      return next(new UnauthorizedError('Token inválido'));
    }
    return next();
  };
}

module.exports = { requireAdmin };

// na fábrica de rotas do domínio, que recebe requireAdmin(config.adminToken) do composition root
router.delete('/patients/:id', requireAdmin, asyncHandler(controller.remove));
```

Em JS, o token assinado segue o mesmo princípio com `crypto.createHmac('sha256', config.sessionSecret)` sobre o payload e a expiração, conferido com `timingSafeEqual`.

**Armadilhas**
- Flask: sem `functools.wraps`, todas as rotas protegidas ganham o mesmo nome de endpoint e o registro falha.
- Express: o alcance de `router.use` (T14).
- Token, senha e header `Authorization` nunca vão para o log.

**Confira:** toda rota do finding tem o middleware na fábrica; sem credencial, 401/403; com a credencial de desenvolvimento, o status da linha de base; cadastro com `"role": "admin"` cria o papel padrão; sinais do SEC-03 de privilégio vindo do body com zero ocorrências.

### T20 · Hash de senha com algoritmo adaptativo

**Resolve:** SEC-05.

**Passos**
1. Use o algoritmo que já está disponível, sem dependência nova: no Flask, `werkzeug.security` (`generate_password_hash`, `check_password_hash`, instalado com o Flask); em Python sem Flask, `hashlib.scrypt` com salt aleatório; em Node, `crypto.scrypt`; em outras stacks, a função do framework (`password_hash` no PHP, `has_secure_password` no Rails, `BCryptPasswordEncoder` no Spring) ou bcrypt/argon2 se já declarado.
2. Hash na escrita (cadastro, troca de senha, seed) e conferência na leitura: o login busca o usuário pelo identificador e confere a senha no código, nunca com `WHERE password = ?`.
3. Senha ausente é erro de validação; nada de senha padrão. Política mínima (`MIN_PASSWORD_LENGTH = 8`) só quando o finding aponta política fraca, e com `Contract`.
4. Seed: senhas geradas com a função nova (e as regras de senha de seed do T01).
5. **Senhas já gravadas no formato antigo.** Banco persistente, que não é recriado no boot: a conferência aceita o formato antigo, e no primeiro login certo regrava com o hash novo (migração no login), isolada numa função. Banco em memória ou recriado pelo seed: dispensa. O `Contract` do finding registra a escolha.

**Antes**

```python
password_hash = hashlib.md5(password.encode()).hexdigest()
row = db.execute("SELECT id FROM patients WHERE email = ? AND password = ?", (email, password_hash)).fetchone()
```

```js
const hash = (p) => Buffer.from(p).toString('base64');
const password = req.body.password || '123456';
```

**Depois**

```python
# src/models/patient_model.py (trecho)
import hashlib
import hmac
from werkzeug.security import check_password_hash, generate_password_hash

def set_password(patient_id, password):
    with transaction() as conn:
        conn.execute(
            "UPDATE patients SET password = ? WHERE id = ?", (generate_password_hash(password), patient_id)
        )

def authenticate(email, password):
    row = get_connection().execute(
        "SELECT id, name, email, role, password FROM patients WHERE email = ?", (email,)
    ).fetchone()
    if row is None:
        return None
    stored = row["password"]
    if stored.startswith(("scrypt:", "pbkdf2:")):
        return row if check_password_hash(stored, password) else None
    if _matches_legacy(stored, password):  # migração no login: confere o formato antigo e regrava
        set_password(row["id"], password)
        return row
    return None

def _matches_legacy(stored, password):
    legacy = hashlib.md5(password.encode()).hexdigest()  # o formato do original, só para conferir e regravar
    return hmac.compare_digest(stored, legacy)  # senha antiga em texto puro: compare_digest(stored, password)
```

```js
// src/utils/password.js
const crypto = require('crypto');
const { promisify } = require('util');

const scrypt = promisify(crypto.scrypt);
const KEY_LENGTH = 64;

async function hashPassword(password) {
  const salt = crypto.randomBytes(16).toString('hex');
  const key = await scrypt(password, salt, KEY_LENGTH);
  return `scrypt$${salt}$${key.toString('hex')}`;
}

async function verifyPassword(password, stored) {
  const [scheme, salt, hex] = String(stored).split('$');
  if (scheme !== 'scrypt' || !salt || !hex) return false;
  const expected = Buffer.from(hex, 'hex');
  const actual = await scrypt(String(password), salt, expected.length);
  return crypto.timingSafeEqual(actual, expected);
}

module.exports = { hashPassword, verifyPassword };
```

```js
// src/controllers/auth.controller.js (trecho)
login = async (req, res) => {
  const { email, password } = requireObject(req.body);
  const patient = await this.patients.findByEmailWithPassword(email);
  if (!patient || !(await verifyPassword(password ?? '', patient.password))) {
    throw new UnauthorizedError('Credenciais inválidas');
  }
  res.json(toPublic(patient));  // o hash nunca sai na resposta (T09)
};
```

**Armadilhas**
- A consulta do login traz o hash: a resposta passa pelo serializador público (T09).
- Coluna de senha com tamanho fixo (`VARCHAR(32)` de MD5) não cabe o hash novo em bancos que respeitam o tamanho; o SQLite ignora. Fora do SQLite, a mudança de coluna vai no `Contract`.
- O sinal "senha gravada crua" do SEC-05 casa com o `UPDATE ... SET password = ?` do código novo, e o de hash rápido casa com a conferência do formato antigo: leia, confirme que o valor gravado é o hash e cite a função de migração no resumo.

**Confira:** sinais do SEC-05 com zero ocorrências, exceto as duas acima, lidas e citadas; login com um usuário do seed funciona; um cadastro novo grava valor com o prefixo do algoritmo (`scrypt:`, `pbkdf2:`, `scrypt$`).

### T21 · Remover interpretação de entrada do cliente

**Resolve:** SEC-08 (e a rota de SQL recebido do SEC-01).

**Passos**
1. Troque interpretação por escolha: o cliente escolhe uma opção de uma lista fechada no código; nunca envia o comando, a expressão ou o caminho.
2. Comando de sistema: `subprocess.run([...])` ou `execFile` com lista de argumentos, sem shell e com timeout.
3. Arquivo: diretório base fixo e conferência de que o caminho resolvido continua dentro dele (`send_from_directory` no Flask; `path.resolve` mais prefixo no Node).
4. `eval`, `exec`, `pickle`, `yaml.load`: formato de dados (`json`, `yaml.safe_load`) ou mapeamento explícito de operações.
5. Funcionalidade que é exatamente executar o que o cliente manda (console SQL, shell administrativo): remova a rota, com `Contract`.

**Antes**

```python
@app.get("/admin/backup")
def backup():
    os.system("sqlite3 clinic.db .dump > " + request.args["file"])

@app.get("/reports/calc")
def calc():
    return {"result": eval(request.args["expr"])}
```

```js
app.get('/files/:name', (req, res) => res.sendFile(path.join(__dirname, 'uploads', req.params.name)));
```

**Depois**

```python
# src/controllers/report_controller.py (trecho)
REPORTS = {  # o cliente escolhe um nome; a regra fica no código
    "by_status": appointment_model.count_by_status,
    "revenue": payment_model.total_revenue,
}

def run_report(self, name):
    report = REPORTS.get(name)
    if report is None:
        raise ValidationError("Relatório inválido. Opções: " + ", ".join(REPORTS))
    return jsonify(report())

# src/services/backup_service.py (trecho): argumentos em lista, sem shell, destino fixo
import subprocess
from pathlib import Path

BACKUP_TIMEOUT_SECONDS = 60

def dump_database(db_path, backup_dir):
    target = Path(backup_dir) / "clinic-backup.sql"
    with open(target, "w", encoding="utf-8") as out:
        subprocess.run(["sqlite3", db_path, ".dump"], stdout=out, check=True, timeout=BACKUP_TIMEOUT_SECONDS)
    return target.name
```

```js
// src/controllers/file.controller.js (trecho)
const path = require('path');

const UPLOAD_DIR = path.resolve(__dirname, '..', '..', 'uploads');  // ou recebido do config

download = async (req, res) => {
  const filePath = path.resolve(UPLOAD_DIR, req.params.name);
  if (!filePath.startsWith(UPLOAD_DIR + path.sep)) throw new NotFoundError('Arquivo não encontrado');
  res.sendFile(filePath);
};
```

**Armadilhas**
- Lista de bloqueio (filtrar `;`, `..`, `&&`) não resolve: sempre aparece um caractere a mais. Use lista de permissão.
- `shlex.quote` não substitui a lista de argumentos sem shell.

**Confira:** sinais do SEC-08 com zero ocorrências; uma chamada com `../` no caminho ou `;` no parâmetro responde 400 ou 404, nunca 200.

### T22 · Substituir API deprecated

**Resolve:** DEP-01.

**Passos**
1. Para cada finding DEP-01, aplique o equivalente moderno da lista do catálogo (`anti-patterns-catalog.md`, seção 8) em **todas** as linhas citadas.
2. Leia o cuidado de compatibilidade da entrada: algumas trocas mudam tipo ou comportamento.
3. Dependência que ficou sem uso sai do manifesto (`body-parser`, por exemplo).

**Antes**

```python
created_at = db.Column(db.DateTime, default=datetime.utcnow)
patient = Patient.query.get(patient_id)
if appointment.starts_at < datetime.utcnow():
    ...
```

```js
app.use(bodyParser.json());
const bytes = new Buffer(text, 'utf8');
res.send(404);
```

**Depois**

```python
# src/utils/clock.py
from datetime import datetime, timezone

def utc_now():
    """UTC sem fuso, como o utcnow() devolvia: compatível com as datas que o SQLite já guarda."""
    return datetime.now(timezone.utc).replace(tzinfo=None)

# src/models/patient.py e chamadores (trecho)
created_at = db.Column(db.DateTime, default=utc_now)
patient = db.session.get(Patient, patient_id)
if appointment.starts_at < utc_now():
    ...
```

```js
app.use(express.json());
const bytes = Buffer.from(text, 'utf8');
res.sendStatus(404);
```

**Armadilhas**
- `datetime.now(timezone.utc)` devolve data com fuso, e o SQLite devolve sem: comparar as duas gera `TypeError`. Padronize num formato só; o `utc_now()` acima mantém o comportamento do `utcnow()` sem o aviso.
- `db.session.get` devolve `None` como o `Query.get`; `get_or_404` vira `db.get_or_404(Model, id)`.

**Confira:** os sinais de cada finding DEP-01 com zero ocorrências; a aplicação sobe sem aviso de deprecation (`python -W default`, `node --trace-deprecation`).

### T23 · Limpeza de legibilidade

**Resolve:** QLT-05, QLT-06, QLT-07.

**Passos**
1. Limpe ao mover o código para a camada nova, não num passe separado sobre arquivos que vão ser apagados.
2. **Nomes:** variáveis internas descritivas, sem sombra de built-in. Nomes de campos do body e da resposta não mudam (contrato).
3. **Código morto:** apague imports, funções e constantes sem referência, depois de buscar o nome no projeto inteiro (seed e testes incluídos). Dependência declarada e não usada sai do manifesto, ou passa a ser usada quando a correção pede (biblioteca de `.env` no config, T01); dependência usada e não declarada entra com a versão instalada.
4. **Verbosidade:** `if/else` que devolve booleano vira a expressão; `SELECT *` vira lista de colunas; `self = this` some com arrow functions; `var` vira `const`/`let`.

**Antes**

```python
import os, sys, json

def check(id):
    u = find_patient(id)
    if u["role"] == "admin":
        return True
    else:
        return False
```

```js
var self = this;
let d = req.body;
```

**Depois**

```python
def is_admin(patient_id):
    patient = find_patient(patient_id)
    return patient["role"] == ROLE_ADMIN
```

```js
const { name, email } = req.body;  // os mesmos campos do body original
```

**Armadilhas**
- Handler ligado por decorator, `add_url_rule` ou router não é código morto.
- Mantenha os pins das outras dependências ao editar o manifesto; não atualize versões de carona.

**Confira:** sinais do QLT-06 e do QLT-07 com zero ocorrências no código novo; o manifesto lista exatamente os pacotes importados.

## 5. Checklist de validação pós-refatoração

Confira antes de imprimir o resumo (SKILL.md, passos 6 e 7). Cada item vira ✓ ou ✗ com a evidência; o que é item do checklist do desafio vai também para o `## MVC Checklist` (`mvc-guidelines.md`, seção 11).

**Aplicação**
- [ ] Sobe com o comando de start original, sem erro, e o log só tem os avisos esperados (chave aleatória, integração de desenvolvimento), nenhum de deprecation.
- [ ] Endpoints do inventário com o mesmo status da linha de base, salvo os `Contract` do relatório.
- [ ] Rota inexistente, JSON inválido e entrada inválida respondem no formato de erro do original.
- [ ] Login com usuário do seed funciona com a senha de `SEED_PASSWORD`; o seed separado, se existe, roda com os imports novos, insere os mesmos registros e não tem senha literal.

**Findings**
- [ ] Todo CRITICAL e HIGH com a transformação aplicada e os sinais do catálogo com zero ocorrências no código novo, ou com a ocorrência lida e justificada (o placeholder de `IN`, a migração de senha).
- [ ] Todo MEDIUM e LOW aplicado ou com o motivo na tabela `Changes`.
- [ ] As quebras de contrato do resumo são exatamente os `Contract` do relatório, nenhuma a mais.
- [ ] Segredos que estavam no código: rotação recomendada no resumo.

**Estrutura**
- [ ] V1 a V8 com zero ocorrências (`mvc-guidelines.md`, seção 4).
- [ ] Composition root único; entry point fino, sem rota, SQL ou regra.
- [ ] Nenhum arquivo antigo sobrando e nenhuma reexportação pelos nomes antigos.
- [ ] `.env.example` com toda variável lida pelo config; manifesto sem dependência morta nem faltando.
- [ ] Nada commitado; bancos locais e `.claude/` intactos.
