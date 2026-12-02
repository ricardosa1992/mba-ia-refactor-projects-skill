# Catálogo de anti-patterns (Fase 2)

Cada entrada diz o que procurar, como confirmar e qual severidade dar. O catálogo é a régua da auditoria: um problema real que não cabe em nenhuma entrada ainda pode ir para o relatório, desde que a severidade seja justificada pela escala abaixo.

## 1. Como usar

1. **Sinais apontam candidatos; a leitura confirma.** As buscas acham linhas suspeitas depressa, mas o finding só existe depois de ler o trecho e conferir o critério de "Confirme". Os anti-patterns estruturais (ARC-01, ARC-02, ARC-04) saem principalmente do mapa da arquitetura da Fase 1, não de busca.
2. **Verifique todos os IDs em todos os arquivos.** "Nenhuma ocorrência" é uma resposta válida para um ID; "não verificado" não é.
3. **Um finding por ID**, com todas as ocorrências (`arquivo:linhas`) e a severidade da ocorrência mais grave. A exceção é o DEP-01: um finding por API deprecated, porque cada uma tem um equivalente moderno diferente.
4. **Sobreposição.** Se o mesmo trecho tem dois problemas distintos (uma rota sem autenticação que executa o SQL recebido no body), são dois findings, cada um com a sua correção. Se dois IDs descrevem o mesmo problema por ângulos diferentes, use o mais específico e cite o outro aspecto na descrição.
5. **Severidade.** Use a padrão da entrada. Mude só pelas regras de "Ajuste" da própria entrada e diga no finding qual regra aplicou.
6. **Título do finding:** o nome do anti-pattern, com um complemento curto quando ajudar (`Hardcoded Credentials (SECRET_KEY, SMTP)`). Registre o ID no finding para a Fase 3 achar a transformação.
7. **Correção.** A linha "Playbook" de cada entrada nomeia a transformação do `refactoring-playbook.md` que resolve o problema; a recomendação do relatório parte dela.

### Escala de severidade

| Severidade | Critério |
|---|---|
| CRITICAL | expõe dados ou credenciais, permite ataque direto (injeção, ação destrutiva sem autenticação) ou elimina a separação de responsabilidades (God Class) |
| HIGH | violação forte de MVC ou SOLID que dificulta muito manutenção e teste: regra de negócio na camada errada, acoplamento sem injeção de dependência, estado global mutável, integridade de dados sem garantia |
| MEDIUM | padronização, duplicação, performance moderada (N+1), validação ausente, tratamento de erro inadequado, configuração de execução insegura, API deprecated |
| LOW | legibilidade: nomes ruins, números mágicos, código morto, `print` no lugar de logging |

### Como buscar

Os padrões estão escritos para a ferramenta **Grep** (ripgrep): copie como estão, ligue `-i` quando a entrada pedir e filtre por linguagem (`type: py`, `type: js`, `glob: *.ts`). O filtro também impede que o próprio catálogo, que é Markdown, apareça nos resultados. Com `output_mode: content` e `-A`/`-B`, você vê o contexto sem abrir o arquivo de novo; com `output_mode: count`, conta repetições. O caractere crase aparece como `\x60` nos padrões. Em Bash, `grep -rnE` do GNU aceita quase todos, mas exige reescapar as aspas: prefira a ferramenta Grep.

Os exemplos de cada entrada são genéricos: mostram a forma do problema em Python e JavaScript, não o código de um projeto específico.

## 2. Índice

| ID | Anti-pattern | Severidade padrão | Detecção |
|---|---|---|---|
| SEC-01 | SQL Injection | CRITICAL | busca |
| SEC-02 | Hardcoded Credentials | CRITICAL | busca |
| SEC-03 | Missing Authentication / Authorization | CRITICAL | inventário + busca |
| SEC-04 | Sensitive Data Exposure | CRITICAL | busca + leitura |
| SEC-05 | Insecure Password Storage | CRITICAL | busca |
| SEC-06 | Simulated Critical Decision | CRITICAL | busca + leitura |
| SEC-07 | Insecure Runtime Configuration | MEDIUM | busca |
| SEC-08 | Command / Code Injection | CRITICAL | busca |
| ARC-01 | God Class / God Module | CRITICAL | mapa da arquitetura |
| ARC-02 | Business Logic in the Wrong Layer | HIGH | mapa + busca |
| ARC-03 | Global Mutable State | HIGH | busca |
| ARC-04 | Tight Coupling without Dependency Injection | HIGH | busca + leitura |
| ARC-05 | Callback Hell | HIGH | busca |
| ARC-06 | Missing Transaction / Referential Integrity | HIGH | leitura |
| ARC-07 | Schema and Seed Coupled to Application Code | MEDIUM | busca |
| ARC-08 | Disorganized Routing / Middleware Misuse | LOW | inventário + leitura |
| PRF-01 | N+1 Query | MEDIUM | busca com contexto |
| PRF-02 | Unbounded Query / In-Memory Aggregation | MEDIUM | busca + leitura |
| ERR-01 | Decentralized Error Handling | MEDIUM | busca |
| ERR-02 | Swallowed Exceptions | MEDIUM | busca |
| QLT-01 | Missing Input Validation | MEDIUM | busca + leitura |
| QLT-02 | Duplicated Code | MEDIUM | leitura + contagem |
| QLT-03 | Print / Console as Logging | LOW | busca |
| QLT-04 | Magic Numbers and Strings | LOW | busca |
| QLT-05 | Poor Naming | LOW | busca + leitura |
| QLT-06 | Dead Code and Unused Imports | LOW | mapa + busca |
| QLT-07 | Verbose or Inconsistent Code | LOW | busca |
| DEP-01 | Deprecated API | MEDIUM ou LOW | busca + versão |

## 3. Segurança

### SEC-01 · SQL Injection · CRITICAL

Query montada por concatenação ou interpolação de valores de entrada, em vez de parâmetros. Permite ler, alterar e apagar dados e entrar sem senha (`' OR '1'='1`).

**Sinais** (`-i`):
- concatenação com `+`: `\b(select|insert|update|delete|where|values|from)\b.*["'\x60]\s*\+`
- continuação de concatenação em várias linhas (a string fecha, recebe a variável e reabre): `["']\s*\+\s*(str\()?\w[\w.\[\]"']*\)?\s*\+\s*["']`
- f-string: `\bf["'][^"']*\b(select|insert|update|delete)\b[^"']*\{`
- `%` ou `.format` aplicados à string SQL: `\b(select|insert|update|delete)\b.*["']\s*(%\s*[\w(]|\.format\()`
- f-string multilinha passada direto para execução: `(execute|executemany|executescript|query|raw|text)\(\s*f["']`
- template literal JS: `\x60[^\x60]*\b(select|insert|update|delete)\b[^\x60]*\$\{`
- SQL recebido do cliente e executado: `\.(execute|executescript|query|run|all|exec)\(\s*(sql|query|stmt|req\.(body|query|params)|request\.)`

**Confirme:** pelo menos um valor montado na query pode vir do cliente (body, query string, parâmetro de rota do tipo texto, campo gravado antes pelo usuário). Leia a query inteira quando ela ocupa várias linhas.

**Não é finding:** placeholders com os valores em argumento separado (`execute("... WHERE id = ?", (id,))`, `execute("... = %s", (x,))`, `db.run("... = ?", [x])`, `$1`, `:nome`); métodos de ORM com filtros, mesmo recebendo f-string (`Model.title.like(f"%{q}%")` vira parâmetro, porque o ORM não concatena o valor na query); fragmentos fixos escolhidos de uma lista fechada (nome de coluna para ordenação). Atenção: `"... %s" % x` é interpolação, e é finding; `execute("... %s", (x,))` é parâmetro, e não é.

```python
cursor.execute("SELECT * FROM users WHERE email = '" + email + "'")
cursor.execute(f"DELETE FROM orders WHERE id = {order_id}")
```

```js
db.all(`SELECT * FROM products WHERE name LIKE '%${term}%'`, cb);
db.run("UPDATE users SET name = '" + req.body.name + "' WHERE id = " + id);
```

**Ajuste:** nenhum. Ocorrências cujo valor já chega como inteiro (conversor `<int:id>` da rota) entram no mesmo finding, porque a correção é a mesma.
**Playbook:** queries parametrizadas.

### SEC-02 · Hardcoded Credentials · CRITICAL

Segredos escritos no código: chave de sessão, senha de banco ou SMTP, chave de API, URI com usuário e senha. Vão para o controle de versão e são iguais em todos os ambientes.

**Sinais** (`-i`):
- atribuição literal a nome sensível: `(secret|pass|pwd|senha|token|api_?key|private_?key|credential|auth_?key)\w*["'\]]*\s*[:=]\s*["'][^"']{3,}["']`
- senhas de seed em literais: `set_password\(\s*["']|["'](admin\d+|12345\d*|senha\d+|password\d+)["']\s*[,)]` (leia as listas de usuários passadas para `INSERT`/`executemany`)
- formatos conhecidos de chave: `\b(sk|pk|rk)_(live|test)_\w{6,}|AKIA[0-9A-Z]{16}|gh[pousr]_\w{20,}|xox[abprs]-|-----BEGIN [A-Z ]*PRIVATE KEY`
- URI com usuário e senha: `\w+://[^/\s:"'@]+:[^@\s"']+@`
- configuração sensível com valor literal: `(SECRET_KEY|DATABASE_URL|SQLALCHEMY_DATABASE_URI|MONGO_URI|REDIS_URL|SMTP_\w+|MAIL_\w+)["'\]]*\s*[:=]\s*["']`
- `.env` versionado: `git ls-files` listando um arquivo `.env` (Bash: `git ls-files | grep -E '(^|/)\.env$'`).

**Confirme:** o valor é um segredo real, não um placeholder (`changeme`, `<sua-chave>`, string vazia). Senhas fixas de usuários de seed ou demonstração contam e entram no mesmo finding.

**Não é finding:** leitura do ambiente (`os.environ["X"]`, `os.getenv("X")`, `process.env.X`); `.env.example` com placeholders; configuração não secreta (porta, host, nome de fila). Um **fallback literal para segredo** (`os.getenv("SECRET_KEY", "dev-key")`, `process.env.JWT_SECRET || "abc"`) é finding: sem a variável, a aplicação sobe em produção com uma chave pública.

```python
app.config["SECRET_KEY"] = "minha-chave-secreta"
SMTP_PASSWORD = "hunter2"
engine = create_engine("postgresql://admin:admin123@db/prod")
```

```js
const config = { dbPass: "prod_pass_123", gatewayKey: "sk_live_EXEMPLO" };
```

**Ajuste:** nenhum.
**Playbook:** configuração via variáveis de ambiente.

### SEC-03 · Missing Authentication / Authorization · CRITICAL

Rota administrativa, destrutiva ou que altera dados de terceiros sem verificar quem chama; ou autenticação de fachada, com token que ninguém valida.

**Sinais:**
- do inventário da Fase 1: rotas do tipo `destrutiva` ou `admin`, e rotas que alteram ou apagam um recurso de outro usuário (`PUT`/`DELETE /users/<id>`);
- mecanismo de autenticação no projeto (`-i`): `login_required|jwt_required|auth_required|requires_auth|before_request|verify_jwt|jwt\.(decode|verify)|passport\.|isAuthenticated|authorization|bearer`. Zero ocorrências significa que nenhuma rota é protegida;
- token falso ou previsível (`-i`): `(fake|dummy|mock)[-_ ]?(jwt|token)|token\w*["']?\s*[:=]\s*["'][^"']*["']\s*\+`;
- papel definido e nunca verificado: `is_admin` ou `role` existem no model, mas não aparecem em rotas nem middlewares;
- privilégio escolhido pelo cliente (`-i`): `(data|payload|body|json)(\.get\(\s*|\[)["'](role|is_?admin|tipo|perfil|permission)\w*["']|req\.body\.(role|is_?admin|tipo|perfil|permission)`. Um cadastro público ou uma atualização que grava o papel enviado no body deixa qualquer pessoa virar admin, mesmo depois que as rotas passarem a exigir login.

**Confirme:** para cada rota sensível, siga o handler: decorator, middleware registrado antes da rota (`app.use`, `before_request`) ou checagem nas primeiras linhas. Um token emitido no login e nunca lido de volta (ninguém lê o header `Authorization`) é autenticação falsa.

```python
@app.route("/admin/reset", methods=["POST"])
def reset():
    db.drop_all()
    db.create_all()
    return {"ok": True}

@app.post("/login")
def login():
    ...
    return {"token": "token-" + str(user.id)}  # previsível e nunca validado
```

```js
app.delete('/api/users/:id', (req, res) => {
  db.run('DELETE FROM users WHERE id = ?', [req.params.id], () => res.sendStatus(204));
});
```

**Ajuste:** CRITICAL quando a rota apaga ou reinicia dados, executa comando ou SQL, altera dados ou privilégios de outro usuário, deixa o cliente escolher o próprio papel, ou quando o token é previsível. HIGH quando a rota administrativa só lê (relatórios, listagens com dados de negócio). Rotas públicas de leitura (catálogo de produtos) não são finding.
**Contrato:** a correção passa a responder 401/403 onde antes respondia 200. É uma quebra intencional: registre no finding.
**Playbook:** middleware de autenticação e autorização.

### SEC-04 · Sensitive Data Exposure · CRITICAL

A API ou os logs entregam o que não deviam: senha ou hash, chave secreta, configuração interna, dado de cartão.

**Sinais** (`-i`):
- campo sensível serializado: `["'](password|senha|pass|pwd|password_hash|hash|secret|token|api_?key|card_?number|cvv)["']\s*:`
- registro inteiro devolvido: `dict\(row\)|res\.json\(\s*(user|users|row|rows)\s*\)|select \* from (users|usuarios|accounts|clientes)`
- configuração na resposta: `["'](secret_?key|db_?path|database_?uri|connection_?string|debug)["']\s*:`
- dado sensível em log: `(print|console\.\w+|log\w*\.\w+)\(.*\b(card|cc|cartao|cvv|password|senha|pwd|token|secret|key)\b`

**Confirme:** o campo chega a uma resposta ou a um log. Siga o serializador (`to_dict`, `toJSON`, montagem manual) até as rotas que o usam e liste essas rotas no finding.

**Não é finding:** a senha lida do request para ser transformada em hash; logs que mascaram (`****1234`); token devolvido no próprio login quando é um token real.

```python
def to_dict(self):
    return {"id": self.id, "email": self.email, "password": self.password}

@app.get("/health")
def health():
    return {"status": "ok", "secret_key": app.config["SECRET_KEY"]}
```

```js
console.log(`Cobrando cartão ${card} com a chave ${config.gatewayKey}`);
db.get('SELECT * FROM users WHERE id = ?', [id], (err, row) => res.json(row));  // inclui a coluna da senha
```

**Ajuste:** CRITICAL para credenciais, hashes de senha, segredos, dados de cartão e dados pessoais de outros usuários em massa. HIGH quando só vazam detalhes de infraestrutura (caminho de arquivo, versão, flag de debug). Mensagem de exceção devolvida ao cliente (`str(e)`) é ERR-01.
**Playbook:** serialização com lista de campos permitidos (e logs mascarados).

### SEC-05 · Insecure Password Storage · CRITICAL

Senha gravada em texto puro, com hash rápido e sem salt (MD5, SHA-1, SHA-256 simples), com codificação reversível (base64) ou com uma senha padrão quando o cliente não envia nenhuma.

**Sinais** (`-i`):
- hash rápido: `hashlib\.(md5|sha1|sha224|sha256|sha512)\(|createHash\(\s*["'](md5|sha1|sha256|sha512)["']`
- senha gravada crua: `\b(insert|update)\b[^;]*\b(senha|password|pass|pwd)\b`
- senha comparada crua: `\bwhere\b[^;]*\b(senha|password|pass|pwd)\s*=|\b(senha|password|pwd)\w*\s*===?\s*\w`
- codificação no lugar de hash: `b64encode|btoa\(|toString\(\s*["']base64["']` perto de senha
- senha padrão: `\b(pwd|pass|password|senha)\w*\s*(\|\||\bor\b|\?\?)\s*["']` e, para variáveis de nome curto, `(\|\||\bor\b|\?\?)\s*["'](123|1234|12345|123456|admin|password|senha)\w*["']`
- política de senha fraca (mínimo abaixo de 8): `len\(\s*(password|senha|pwd)\w*\s*\)\s*<\s*[1-7]\b|(password|senha|pwd)\w*\.length\s*<\s*[1-7]\b`

**Confirme:** o valor é uma senha, e não um checksum de arquivo, ETag ou chave de cache.

**Não é finding:** `generate_password_hash`/`check_password_hash` (Werkzeug), `bcrypt`, `argon2`, `scrypt`, `pbkdf2_hmac` com salt aleatório e número alto de iterações.

```python
user.password = hashlib.md5(pwd.encode()).hexdigest()
cursor.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, pwd))
```

```js
const hash = (p) => Buffer.from(p).toString('base64').substring(0, 10);
const pass = req.body.pwd || '123456';
```

**Ajuste:** MEDIUM quando o único problema é a política fraca, com o armazenamento correto.
**Atenção na correção:** trocar o algoritmo invalida as senhas já gravadas; o seed precisa gerar as senhas com o hash novo. Registre isso no finding.
**Playbook:** hash de senha com algoritmo adaptativo.

### SEC-06 · Simulated Critical Decision · CRITICAL

Uma decisão que deveria vir de um sistema externo ou de uma regra verificável (aprovar pagamento, validar identidade, liberar acesso) é tomada por uma heurística local que qualquer cliente satisfaz.

**Sinais** (`-i`):
- decisão por prefixo ou formato do dado: `(card|cc|cartao|card_?number|cpf|token)\w*\.(startswith|endswith)\(|(card|cc|cartao)\w*\[0\]\s*===?`
- aprovação atribuída direto: `\?\s*["'](paid|approved|aprovado|pago)["']|status\w*\s*=\s*["'](paid|approved|aprovado|pago)["']`
- chave de gateway sem cliente HTTP: configuração com `gateway|stripe|paypal|pagarme|mercadopago|payment\w*key` e nenhuma chamada `requests\.|httpx|fetch\(|axios|https?\.request|stripe\.`
- marcadores no fluxo: `\b(mock|fake|stub|simula\w*|TODO|FIXME)\b`

**Confirme:** a decisão libera algo de valor (pedido pago, matrícula, acesso) em código de produção, e não atrás de uma configuração de teste.

**Não é finding:** um gateway falso injetado por configuração e desligado em produção. Integração não crítica simulada, como email "enviado" com `print`, também não: é ARC-04 ou QLT-03.

```python
approved = payload["card_number"].startswith("4")
order.status = "PAID" if approved else "DENIED"
```

```js
const status = card.startsWith('4') ? 'PAID' : 'DENIED';
```

**Ajuste:** nenhum.
**Playbook:** isolar integração externa atrás de uma interface.

### SEC-07 · Insecure Runtime Configuration · MEDIUM

Modo de desenvolvimento fixo no código, aberto na rede: debugger interativo, CORS liberado com credenciais.

**Sinais:**
- debug fixo: `debug\s*=\s*True|["']?DEBUG["'\]]*\s*[:=]\s*(True|true|1|["']true["'])`
- bind em todas as interfaces: `host\s*=\s*["']0\.0\.0\.0["']|listen\([^)]*["']0\.0\.0\.0["']`
- PIN do debugger desligado: `WERKZEUG_DEBUG_PIN`
- CORS com credenciais (`-i`): `supports_credentials\s*=\s*True|credentials:\s*true` (leia a origem configurada)

**Confirme:** o valor não vem do ambiente. No Flask, `app.run(debug=True)` no `__main__` conta, porque é o comando de start do projeto.

**Não é finding:** `app.listen(porta)` no Node, que já escuta em todas as interfaces por padrão; `0.0.0.0` lido de variável de ambiente para rodar em container.

```python
app.run(host="0.0.0.0", port=5000, debug=True)
```

```js
app.use(cors({ origin: true, credentials: true }));
```

**Ajuste:** CRITICAL quando o debugger do Werkzeug está exposto na rede com o PIN desligado. LOW quando há só `host="0.0.0.0"`, sem debug.
**Playbook:** configuração via variáveis de ambiente.

### SEC-08 · Command / Code Injection · CRITICAL

Entrada do cliente chega a um interpretador que não é o banco: shell, `eval`, desserialização de objetos, sistema de arquivos ou template. (SQL montado com entrada é SEC-01.)

**Sinais:**
- shell: `os\.system\(|os\.popen\(|subprocess\.\w+\([^)]*shell\s*=\s*True|child_process|\bexecSync\(|\bexec\(\s*\x60`
- avaliação de código: `\beval\(|\bexec\(|new Function\(|vm\.runIn\w*\(|setTimeout\(\s*["'\x60]`
- desserialização de objetos: `pickle\.loads?\(|marshal\.loads\(|jsonpickle\.decode\(|yaml\.load\(|node-serialize|unserialize\(`
- caminho de arquivo vindo do cliente: `(open|send_file|readFile\w*|createReadStream|sendFile)\(.*(request\.|req\.(params|query|body))`
- template montado com entrada: `render_template_string\(`

**Confirme:** o valor que chega ao interpretador vem do cliente, direto ou depois de gravado. Em JS, `regex.exec(texto)` é método de expressão regular, não execução de comando.

**Não é finding:** `subprocess.run([...])` com lista de argumentos fixos e `shell=False`; `yaml.safe_load` ou `yaml.load(..., Loader=SafeLoader)`; `send_from_directory` com diretório fixo; `json.loads`/`JSON.parse`.

```python
os.system("ping -c 1 " + request.args["host"])
obj = pickle.loads(request.data)
```

```js
exec(`convert ${req.query.file} out.png`);
res.sendFile(path.join(__dirname, 'uploads', req.params.name));  // ../ sai da pasta
```

**Ajuste:** nenhum.
**Playbook:** remover interpretação de entrada do cliente (lista fechada de valores, argumentos em lista, formato seguro).

## 4. Arquitetura

### ARC-01 · God Class / God Module · CRITICAL

Uma classe ou módulo concentra **3 ou mais** destas responsabilidades: roteamento/HTTP, regra de negócio, acesso a dados, schema/seed, integração externa, configuração. E é ali que está a maior parte do código do projeto ou de um domínio.

**Sinais:**
- mapa da arquitetura da Fase 1: arquivo ou classe com 3 ou mais responsabilidades;
- um mesmo arquivo casa com o padrão de rotas do inventário, com sinais de SQL/ORM (SEC-01, ARC-02) e com integração (`smtplib|nodemailer|requests\.|axios|fetch\(`);
- métodos de infraestrutura e de rota na mesma classe (`-i`): `(init_?db|setup_?routes|register_?routes|create_?tables)`;
- um módulo de dados com funções de vários domínios e regra embutida (produtos, pedidos, relatórios no mesmo arquivo, com cálculo de total e desconto).

**Confirme:** liste as responsabilidades com o `arquivo:linha` de cada uma; elas viram a descrição do finding. Cite o intervalo da classe ou do módulo (`arquivo:inicio-fim`).

```python
class Store:
    def __init__(self):
        self.conn = sqlite3.connect("store.db")
        self.conn.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, total REAL)")

    def register_routes(self, app):
        app.add_url_rule("/orders", view_func=self.create_order, methods=["POST"])

    def create_order(self):
        data = request.get_json()
        total = sum(i["price"] * i["qty"] for i in data["items"])
        self.conn.execute("INSERT INTO orders (total) VALUES (?)", (total,))
        smtplib.SMTP("smtp.example.com").sendmail("loja@example.com", data["email"], "ok")
        return {"total": total}
```

```js
class AppManager {
  constructor() { this.db = new sqlite3.Database(':memory:'); }
  initDb() { this.db.run('CREATE TABLE orders (id INTEGER PRIMARY KEY, total REAL)'); }
  setupRoutes(app) {
    app.post('/orders', (req, res) => {
      const total = req.body.items.reduce((s, i) => s + i.price * i.qty, 0);
      this.db.run('INSERT INTO orders (total) VALUES (?)', [total], () => res.json({ total }));
    });
  }
}
```

**Ajuste:** com menos de 3 responsabilidades não é God Class: avalie ARC-02. Um arquivo grande com vários domínios e uma só responsabilidade (só acesso a dados, por exemplo) também não: é organização (ARC-08).
**Playbook:** extrair model; extrair controller e service.

### ARC-02 · Business Logic in the Wrong Layer · HIGH

A regra está fora do lugar: SQL e cálculo dentro da rota, decisão de negócio dentro da função de acesso a dados, conceitos HTTP no model, efeito colateral (notificação, email) no controller. Inclui camadas que existem só no nome: pasta `services/` que ninguém usa enquanto as rotas fazem tudo.

**Sinais:**
- acesso a dados em arquivo de rotas ou controllers: `\b(cursor\(|execute\(|session\.(add|commit|delete|query)|\.query\.|db\.(run|all|get|each|exec)\()`
- cálculo e decisão em rotas (`-i`): `\+=|sum\(|\.reduce\(|total|desconto|discount|overdue|atrasad|percent`
- HTTP em model ou service: `request\.|jsonify|res\.status|abort\(`
- orquestração em função de dados: uma mesma função de model valida estoque, calcula total e grava em várias tabelas;
- efeito colateral no controller (`-i`): `smtplib|send_?mail|notify|print\(\s*f?["'](enviando|sending)`
- camada criada e ignorada: métodos de model ou service sem chamadas (QLT-06) enquanto as rotas reimplementam a mesma regra (QLT-02).

**Confirme:** o trecho decide ou calcula, não apenas lê a entrada e chama outra camada.

```python
@bp.get("/reports/summary")
def summary():
    tasks = Task.query.all()
    overdue = 0
    for t in tasks:
        if t.due_date and t.due_date < datetime.now() and t.status != "done":
            overdue += 1
    return jsonify({"total": len(tasks), "overdue": overdue})
```

```js
router.post('/orders', (req, res) => {
  const total = req.body.items.reduce((s, i) => s + i.price * i.qty, 0);
  const discount = total > 1000 ? 0.1 : 0;
  db.run('INSERT INTO orders (total) VALUES (?)', [total * (1 - discount)], () => res.sendStatus(201));
});
```

**Ajuste:** nenhum. Se o sistema inteiro está numa classe, o finding é ARC-01, e este trecho vira evidência dele.
**Playbook:** extrair controller e service; extrair model.

### ARC-03 · Global Mutable State · HIGH

Variável de módulo ou global que muda depois do boot e é compartilhada entre requests: conexão única, cache, contadores, lista usada como "banco".

**Sinais:**
- Python: `^\s*global\s+\w+`; variável de módulo mutável: `^[a-z_]\w*\s*=\s*(\[\]|\{\}|None|0|set\(\))\s*$`; conexão compartilhada entre threads: `check_same_thread\s*=\s*False`
- JS: `^(let|var)\s+\w+\s*=` (nível de módulo, coluna 0); `global\.\w+\s*=`; export de objeto mutável (`-i`): `module\.exports\s*=\s*\{[^}]*\b(cache|state|store|counter|total)\w*`
- estado em instância usada como persistência: `(self|this)\.\w+\s*=\s*(\[\]|\{\})` em serviços (leia se a instância vive por processo ou por request).

**Confirme:** alguém reatribui ou altera o valor depois do boot (leia quem escreve nele).

**Não é finding:** constantes em maiúsculas nunca reatribuídas; o objeto da aplicação, routers e loggers; extensões feitas para ficar no módulo (`db = SQLAlchemy()`); pool de conexões criado uma vez no composition root e injetado.

```python
_conn = None

def get_db():
    global _conn
    if _conn is None:
        _conn = sqlite3.connect("app.db", check_same_thread=False)
    return _conn
```

```js
let cache = {};
let totalRevenue = 0;
module.exports = { cache, totalRevenue };
```

**Ajuste:** MEDIUM quando o valor só é escrito no boot e fica privado ao módulo (configuração carregada uma vez, por exemplo).
**Playbook:** remover estado global com injeção de dependência.

### ARC-04 · Tight Coupling without Dependency Injection · HIGH

A classe ou função cria as próprias dependências de infraestrutura (conexão, cliente SMTP, cliente HTTP) com a configuração fixa. Não dá para testar sem a infraestrutura real nem trocar a implementação. Inclui I/O externo bloqueante feito dentro do request.

**Sinais:**
- infraestrutura instanciada dentro de classe ou função de negócio: `(smtplib\.SMTP|SMTP_SSL|nodemailer\.createTransport|new\s+sqlite3\.Database|sqlite3\.connect|create_engine|new\s+\w*(Client|Service|Repository)|requests\.Session)\(`
- serviço instanciado no módulo de rotas: `^\w+\s*=\s*\w+(Service|Client|Manager)\(\)`
- chamada externa síncrona no handler: `requests\.(get|post|put|delete)\(|urlopen\(|\.sendmail\(` (leia se há timeout ou fila)

**Confirme:** a dependência é fixa (não chega por parâmetro, construtor ou factory), então um teste não consegue substituí-la.

**Não é finding:** o composition root (`app.py`, `create_app()`, `server.js`) criando as dependências e passando adiante; esse é o lugar certo.

```python
class NotificationService:
    def __init__(self):
        self.smtp = smtplib.SMTP("smtp.gmail.com", 587)
        self.notifications = []
```

```js
class OrderService {
  constructor() {
    this.db = new sqlite3.Database('app.db');
    this.mailer = nodemailer.createTransport({ host: 'smtp.example.com' });
  }
}
```

**Ajuste:** MEDIUM quando a dependência fixa não faz I/O (classe utilitária pura).
**Playbook:** injeção de dependência pelo composition root; isolar integração externa atrás de uma interface.

### ARC-05 · Callback Hell · HIGH

Fluxo assíncrono com callbacks aninhados em vários níveis, com a regra de negócio e a resposta HTTP lá no fundo. Erros se perdem entre os níveis e a conclusão de operações paralelas é controlada à mão.

**Sinais:**
- callback de erro muito indentado: `^\s{12,}.*(function\s*\(\s*err|\(\s*err\s*[,)].*=>)`
- contador manual de conclusão (`-i`): `\w*(pending|count|remaining)\w*\s*(--|-=)`
- troca de contexto: `(const|let|var)\s+(self|that|_this)\s*=\s*this`
- Python: callbacks passados como argumento e aninhados (`callback=`, `add_done_callback`, lambdas encadeadas).

**Confirme:** 3 ou mais níveis no mesmo fluxo, ou resposta enviada de dentro do nível mais profundo.

```python
def checkout(data, done):
    find_course(data["course_id"], lambda course:
        charge(data["card"], course.price, lambda payment:
            enroll(data["user_id"], course.id, lambda enrollment:
                done({"enrollment_id": enrollment.id}))))
```

```js
db.get('SELECT * FROM courses WHERE id = ?', [id], (err, course) => {
  db.run('INSERT INTO enrollments (course_id) VALUES (?)', [id], function (err) {
    db.run('INSERT INTO payments (enrollment_id) VALUES (?)', [this.lastID], (err) => {
      res.json({ ok: true });
    });
  });
});
```

**Ajuste:** MEDIUM para 2 níveis sem regra de negócio dentro.
**Playbook:** callbacks para async/await (com wrapper em Promise para drivers de callback, como `util.promisify`).

### ARC-06 · Missing Transaction / Referential Integrity · HIGH

Operação que grava em várias tabelas sem transação, ou remoção de um registro pai que deixa filhos órfãos. Uma falha no meio deixa o banco num estado que nenhuma regra permite.

**Sinais:**
- presença de transação (`-i`): `\b(BEGIN|COMMIT|ROLLBACK)\b|\.rollback\(|\.begin\(|\.transaction\(`. Sem nenhuma, leia toda função com 2 ou mais escritas;
- várias escritas na mesma função: `\b(insert|update|delete)\b` (`-i`), `session\.add\(`, `\.save\(`, `db\.run\(` repetidos;
- verificação e escrita separadas (`-i`): `if .*\b(estoque|stock|saldo|balance)\b.*[<>]` seguido de `UPDATE`;
- remoção sem cascata: `DELETE FROM` de uma tabela referenciada por outras (`<tabela>_id`), DDL sem `FOREIGN KEY`/`ON DELETE`, SQLite sem `PRAGMA foreign_keys`, `relationship(` sem `cascade=`, ou laço que apaga os filhos à mão dentro da rota.

**Confirme:** descreva o estado parcial concreto que uma falha produz (pedido sem itens, estoque baixado sem pedido, pagamento sem matrícula, tarefas de um usuário que não existe mais).

```python
cur.execute("INSERT INTO orders (user_id) VALUES (?)", (user_id,))
order_id = cur.lastrowid
for item in items:
    cur.execute("INSERT INTO order_items (order_id, product_id) VALUES (?, ?)", (order_id, item["id"]))
    cur.execute("UPDATE products SET stock = stock - ? WHERE id = ?", (item["qty"], item["id"]))
conn.commit()  # sem try/rollback: um erro no segundo item deixa o pedido pela metade
```

```js
db.run('DELETE FROM users WHERE id = ?', [id], () => res.send('ok'));  // matrículas e pagamentos ficam órfãos
```

**Ajuste:** nenhum. Se a remoção também não exige autenticação, isso é um segundo finding (SEC-03).
**Playbook:** transação explícita e integridade referencial.

### ARC-07 · Schema and Seed Coupled to Application Code · MEDIUM

O schema é criado dentro da função que abre a conexão ou dentro da classe de negócio, o seed roda no boot, ou o caminho do banco está fixo (inclusive `:memory:`, que apaga os dados a cada reinício).

**Sinais:**
- DDL no código da aplicação (`-i`): `create table`. Veja em que função está (`get_db`, `connect`, construtor, `initDb`);
- seed no boot (`-i`): `insert into` em função de inicialização ou de conexão;
- banco fixo: `:memory:|sqlite:///|\.connect\(\s*["'][^"']+\.db["']|new\s+sqlite3\.Database\(\s*["']`; caminho em variável: `\w*(db_?path|database|db_?file)\w*\s*=\s*["'][^"']+\.(db|sqlite3?)["']` (`-i`)

**Não é finding:** `db.create_all()` dentro de `create_app()` ou do entry point, num projeto SQLite sem migrations; seed num script separado; `:memory:` em testes.

```python
def get_db():
    conn = sqlite3.connect("shop.db")
    conn.execute("CREATE TABLE IF NOT EXISTS products (id INTEGER PRIMARY KEY, name TEXT)")
    return conn
```

```js
this.db = new sqlite3.Database(':memory:');
this.db.run("INSERT INTO users (name, pass) VALUES ('admin', '123')");
```

**Ajuste:** LOW quando o problema é só o caminho do banco fixo, sem schema ou seed na conexão.
**Playbook:** configuração via variáveis de ambiente; extrair model (schema e seed num módulo de banco próprio).

### ARC-08 · Disorganized Routing / Middleware Misuse · LOW

Rotas registradas uma a uma no entry point, rotas de um domínio no arquivo de outro, rotas registradas dentro de métodos de classe; ou preocupações transversais (autenticação, parse de JSON, tratamento de erro) repetidas em cada rota em vez de um middleware.

**Sinais:**
- registro manual em série: `add_url_rule\(` repetido no entry point; `setup_?routes|register_?routes` em classes;
- rota fora do domínio do arquivo: compare o prefixo de cada rota do inventário com o nome do arquivo;
- mesmo bloco no início de cada handler (checagem de JSON, de usuário, `try`);
- ordem de middleware no Express: handler de erro (`app.use((err, ...`) registrado antes das rotas, ou `express.json()` depois delas.

```python
app.add_url_rule("/products", "list_products", controllers.list_products)
app.add_url_rule("/products/<int:id>", "get_product", controllers.get_product)
# ... uma linha por rota no entry point
```

```js
app.use((err, req, res, next) => res.status(500).json({ error: 'internal' }));
app.use('/api', router);  // registrado antes das rotas, o handler de erro nunca é alcançado
```

**Ajuste:** MEDIUM quando uma preocupação transversal se repete em cada rota ou a ordem dos middlewares muda o comportamento.
**Playbook:** rotas por domínio (Blueprint / Router) com middlewares.

## 5. Performance

### PRF-01 · N+1 Query · MEDIUM

Uma query para buscar a lista e mais uma (ou mais várias) para cada item dela. O número de queries cresce com o volume de dados.

**Sinais:**
- laço com consulta dentro: busque `^\s*for\s+.+\s+in\s+.+:|\.(forEach|map)\(` com `-A 8` e procure no contexto `execute\(|\.query\b|\.get\(|db\.(get|all)\(|session\.|\.filter`
- ORM dentro de laço: `\w+\.query\.(get|filter|filter_by)\(` ou acesso a relacionamento na serialização (`len\(\w+\.\w+\)`, `\.\w+\.count\(\)`)
- JS: `db\.(get|all)\(` dentro de callbacks de `forEach`, geralmente com os contadores de ARC-05

**Confirme:** a lista percorrida cresce com os dados (todos os pedidos, todos os usuários), não é de tamanho fixo.

```python
orders = cur.execute("SELECT * FROM orders").fetchall()
for o in orders:
    items = cur.execute("SELECT * FROM order_items WHERE order_id = ?", (o["id"],)).fetchall()

for task in Task.query.all():
    owner = User.query.get(task.user_id)
```

```js
courses.forEach((c) => {
  db.all('SELECT * FROM enrollments WHERE course_id = ?', [c.id], (err, rows) => { /* ... */ });
});
```

**Ajuste:** nenhum.
**Playbook:** N+1 para JOIN ou eager loading.

### PRF-02 · Unbounded Query / In-Memory Aggregation · MEDIUM

A rota carrega a tabela inteira para devolver ou para contar: listagem sem limite numa tabela que cresce com o uso, ou estatística calculada em Python/JS sobre todos os registros em vez de `COUNT`, `SUM` e `GROUP BY` no banco.

**Sinais:**
- carga total (`-i`): `\.query\.all\(\)|\.all\(\)\s*$|fetchall\(\)|db\.all\(\s*["'\x60]\s*select` sem `limit|offset|paginate|page` no mesmo handler
- contagem em memória: `len\(\s*\w+(\.query)?\.(all|filter\w*)\(|len\(\s*\[\s*\w+\s+for\s+|\.filter\([^)]*\)\.length|rows\.length`
- soma em memória: `sum\(\s*\w+\.\w+\s+for\s+|\.reduce\(` sobre o resultado de uma consulta

**Confirme:** a tabela cresce com o uso (pedidos, tarefas, matrículas, logs), não é uma tabela de referência pequena (categorias, status).

**Contrato:** a correção mantém a resposta padrão. Paginação entra como opcional (`?page=&per_page=`), e a agregação vai para o banco com o mesmo formato de saída.

```python
tasks = Task.query.all()
done = len([t for t in tasks if t.status == "done"])
```

```js
db.all('SELECT * FROM orders', [], (err, rows) => res.json({ count: rows.length }));
```

**Ajuste:** LOW quando é só a listagem sem paginação, com as agregações já feitas no banco.
**Playbook:** agregação no banco e paginação opcional.

## 6. Tratamento de erro

### ERR-01 · Decentralized Error Handling · MEDIUM

Cada handler trata erro do seu jeito, com `try/except` copiado, mensagens de exceção devolvidas ao cliente e formatos de erro diferentes; não há handler central.

**Sinais:**
- detalhe interno na resposta: `str\(e\)|repr\(e\)|traceback\.format_exc\(\)` em `jsonify`/`return`; JS `(err|error)\.(message|stack)` dentro de `res.`
- bloco repetido: `except Exception` ou `res\.status\(500\)` contados por arquivo (`output_mode: count`); 3 ou mais num arquivo de rotas ou controllers é o sinal
- handler central ausente: Flask `errorhandler\(|register_error_handler\(|app_errorhandler\(`; Express `app\.use\(\s*(function\s*\w*\s*)?\(\s*err\s*,`. Zero ocorrências significa que não existe
- formatos misturados: algumas rotas com `send("texto")`, outras com `json({...})`

```python
try:
    ...
except Exception as e:
    return jsonify({"erro": str(e)}), 500  # repetido em cada função
```

```js
if (err) return res.status(500).send('Erro DB');  // cada rota com a sua mensagem; sem middleware de erro
```

**Ajuste:** nenhum.
**Playbook:** error handler central.

### ERR-02 · Swallowed Exceptions · MEDIUM

O erro é capturado e descartado: nem registrado, nem propagado. A falha real some e o cliente recebe uma resposta enganosa.

**Sinais:**
- `except` sem tipo: `except\s*:`
- exceção descartada: `except[^:]*:\s*(pass|continue)\s*$`; ou `except.*:` com `-A 1` mostrando `pass`
- JS: `catch\s*(\(\s*\w*\s*\))?\s*\{\s*\}`; `\.catch\(\s*\(\)\s*=>\s*(\{\s*\}|null|undefined)\s*\)`
- callback que ignora o erro: `\(\s*err\b[^)]*\)\s*=>|function\s*\(\s*err` (leia se `err` é usado)
- retorno silencioso: `except Exception[^:]*:\s*$` seguido de `return (None|False|\[\]|\{\})`

**Confirme:** o erro não é registrado nem repassado. Um `except` sem tipo que vira resposta genérica também conta, porque captura até `KeyboardInterrupt` e esconde a causa.

```python
try:
    db.session.commit()
except:
    return jsonify({"error": "falhou"}), 400
```

```js
db.run('INSERT INTO audit_logs (action) VALUES (?)', [msg], (err) => {
  res.json({ ok: true });  // err nunca é olhado
});
```

**Ajuste:** nenhum.
**Playbook:** error handler central (exceções específicas e propagação).

## 7. Qualidade

### QLT-01 · Missing Input Validation · MEDIUM

O handler usa a entrada sem checar presença, tipo e formato, ou valida na criação e não na atualização. Entrada inválida vira erro 500 ou dado inconsistente gravado.

**Sinais:**
- corpo usado sem checagem: `request\.(get_json|json)\b` e `req\.body\.\w+` (leia se há tratamento para `None` e para tipo)
- conversão sem tratamento: `(int|float)\(\s*(request\.|data\[|data\.get|\w+\.get\()`; JS `(parseInt|parseFloat|Number)\(\s*req\.`
- atribuição em massa: `setattr\(\s*\w+\s*,\s*\w+\s*,|for\s+\w+,\s*\w+\s+in\s+\w+\.items\(\)|Object\.assign\(\s*\w+\s*,\s*req\.body|\.\.\.req\.body`
- nenhuma biblioteca de validação (`marshmallow|pydantic|wtforms|cerberus|jsonschema|joi|zod|yup|express-validator|celebrate`) e validação manual diferente entre criar e atualizar

**Confirme:** descreva a entrada que quebra (body ausente, texto onde se espera número) e o que acontece.

```python
data = request.get_json()
price = float(data["price"])  # body ausente ou "abc" geram 500
```

```js
const qty = parseInt(req.body.qty);  // NaN segue para o banco
db.run('UPDATE products SET stock = stock - ? WHERE id = ?', [qty, id]);
```

**Ajuste:** HIGH para atribuição em massa de campos que o cliente não deveria controlar (preço, status, dono do registro). Quando o campo é de privilégio (`role`, `is_admin`), o finding é SEC-03, mesmo que a cópia seja campo a campo.
**Playbook:** validação de entrada na borda.

### QLT-02 · Duplicated Code · MEDIUM

O mesmo bloco ou a mesma regra copiados em vários lugares: montagem de dicionário, validação de criar e atualizar, regra de negócio recalculada em cada rota, funções quase idênticas.

**Sinais:**
- montagem de dicionário repetida: `["']\w+["']\s*:\s*row\[["']\w+["']\]` contada por arquivo
- regra recalculada: escolha uma expressão característica (comparação de datas, lista de status) e conte com `output_mode: count` em todo o projeto
- método existente ignorado: o model tem o método (`is_overdue`, `to_dict`) e as rotas refazem a conta à mão
- funções quase idênticas (listar por usuário e listar todos): leitura

**Confirme:** 2 ou mais cópias de 5 ou mais linhas, ou a mesma regra de negócio em 2 ou mais lugares.

```python
# em três rotas diferentes, com Task.is_overdue() já existente no model
if task.due_date and task.due_date < datetime.now() and task.status != "done":
    overdue = True
```

```js
// o mesmo mapeamento em três handlers
const dto = { id: row.id, name: row.name, email: row.email };
```

**Ajuste:** LOW quando são só 2 cópias de um bloco curto e trivial.
**Playbook:** consolidar duplicação em função ou método do model.

### QLT-03 · Print / Console as Logging · LOW

`print` e `console.log` no lugar de um logger com nível e formato.

**Sinais:** `^\s*print\(` (Python), `console\.(log|info|warn|error|debug)\(` (JS). Confirme a ausência de logger: `import logging|getLogger|winston|pino|bunyan|morgan`.

**Não é finding:** scripts executados à parte (seed, migrations) mostrando progresso.

```python
print(f"Pedido {pedido_id} criado")
```

```js
console.log(`[LOG] Salvando no cache: ${key}`);
```

**Ajuste:** se o log contém dado sensível, o problema principal é SEC-04.
**Playbook:** logging configurado no composition root.

### QLT-04 · Magic Numbers and Strings · LOW

Valores de negócio soltos no código: faixas de desconto, limites, listas de status, papéis e categorias escritas no meio da lógica.

**Sinais:**
- números em comparação ou cálculo: `[<>]=?\s*\d{2,}\b|\*\s*0\.\d+|range\(\s*\d{3,}`
- listas literais em condições: `\bin\s*[\[(]\s*["']|\[\s*["'][\w ]+["'](\s*,\s*["'][\w ]+["'])+\s*\]`
- strings de estado comparadas: `===?\s*["'][A-Z_]{3,}["']`
- constante definida num módulo e o mesmo literal repetido em outro (veja também QLT-06)

**Não é finding:** códigos HTTP nas respostas, `0`, `1`, `-1`, porta no módulo de configuração, mensagens.

```python
if total > 10000:
    desconto = total * 0.1
```

```js
if (attempts > 5) lock(user);
const status = ok ? 'PAID' : 'DENIED';
```

**Ajuste:** nenhum.
**Playbook:** constantes nomeadas.

### QLT-05 · Poor Naming · LOW

Nomes de uma ou duas letras fora de laços e lambdas, nomes genéricos (`data`, `temp`, `obj`), sombra de built-in, mistura de idiomas no mesmo módulo.

**Sinais:**
- nomes curtos: JS `\b(let|const|var)\s+[a-z]{1,2}\s*=`; Python `^\s*[a-z]{1,2}\s*=\s*`
- sombra de built-in em Python: `def\s+\w+\(([^)]*,\s*)?(id|type|list|dict|input|filter|format|hash|max|min|sum|str|object|all|any)\s*[,)=]`
- nomes genéricos: `\b(data|info|temp|tmp|obj|stuff)\d*\s*=` (leia o contexto)

**Contrato:** nomes de campos do body e da resposta fazem parte da API. Reporte-os, mas a correção renomeia só as variáveis internas.

```python
def get(id):
    u = User.query.get(id)
```

```js
let u = req.body.usr;
let cc = req.body.card;
```

**Ajuste:** nenhum.
**Playbook:** limpeza de legibilidade.

### QLT-06 · Dead Code and Unused Imports · LOW

Imports, funções, constantes e métodos que ninguém usa. Confundem quem mantém e costumam esconder duplicação (QLT-02), quando a função existe e as rotas refazem a regra.

**Sinais:**
- imports: liste `^\s*(import|from)\s+` e `require\(` e conte cada nome importado no próprio arquivo (`output_mode: count`); 1 ocorrência é a do import;
- definido e nunca referenciado: busque o nome em todo o projeto; use o nome qualificado quando houver homônimos (mapa da Fase 1);
- constante definida e ignorada, com o literal repetido em outro lugar;
- dependência declarada e não usada: para cada pacote do manifesto, busque o nome de import (que pode diferir do nome do pacote: `python-dotenv` é `dotenv`, `flask-cors` é `flask_cors`, `PyYAML` é `yaml`); zero imports é finding. A Fase 1 já anota esse desvio; aqui ele vira finding;
- dependência usada e não declarada: import de pacote de terceiros que não está no manifesto (a aplicação não sobe num ambiente limpo);
- linters já instalados no projeto (`ruff`, `pyflakes`, `node_modules/.bin/eslint`) podem confirmar. Não instale nada na Fase 2.

**Não é finding:** handlers ligados por decorator, `add_url_rule` ou router; `__init__.py` de pacote; seed e migrations; API pública de um pacote usada por testes.

```python
import os, sys, json  # nenhum usado

def validate_email(email):  # nunca chamada
    ...
```

```js
const { config, totalRevenue } = require('./utils');  // totalRevenue nunca é lido
```

**Ajuste:** MEDIUM quando há dependência usada e não declarada, porque a aplicação deixa de subir num ambiente limpo.
**Playbook:** limpeza de legibilidade (remover código morto).

### QLT-07 · Verbose or Inconsistent Code · LOW

Código mais longo do que precisa ou com estilos misturados: `if/else` que devolve booleano, `SELECT *`, `self = this` ao lado de arrow functions, `var` num projeto que usa `let`/`const`, dicionário montado à mão quando já existe serializador.

**Sinais:**
- `if/else` booleano (multiline): `if .+:\s*\n\s*return True\s*\n\s*else:\s*\n\s*return False`
- `select \*` (`-i`)
- `(const|let|var)\s+(self|that|_this)\s*=\s*this`
- `\bvar\s+` em arquivos que também usam `let`/`const`

```python
def is_admin(self):
    if self.role == "admin":
        return True
    else:
        return False
```

```js
const self = this;
app.post('/x', function (req, res) { self.db.run(/* ... */); });
```

**Ajuste:** se o `SELECT *` leva colunas sensíveis até a resposta, o problema é SEC-04.
**Playbook:** limpeza de legibilidade.

## 8. APIs deprecated

### DEP-01 · Deprecated API · MEDIUM ou LOW

Uso de API marcada como deprecated, legada ou já removida em relação à versão do projeto.

**Regras:**

1. **Uma API só é deprecated em relação a uma versão.** Compare com as versões da Fase 1 (lockfile, pin ou faixa do manifesto) e, para a biblioteca padrão, com a versão da linguagem. Sem versão declarada, julgue pela versão local e diga isso no finding.
2. **Um finding por API**, com todas as linhas e o título `Deprecated API: <api>`.
3. **Severidade:** MEDIUM quando a API emite aviso em tempo de execução na versão do projeto ou já foi removida na versão seguinte do pacote (o upgrade quebra o boot); LOW quando é só legado documentado, sem aviso.
4. **Recomendação:** o equivalente moderno da lista e o cuidado de compatibilidade, quando houver.

**Playbook:** substituir API deprecated (com o equivalente moderno do item da lista abaixo).

Cada item traz: API, versão em que mudou, sinal de busca, equivalente moderno e severidade.

#### Python

- **`datetime.utcnow()`, `datetime.utcfromtimestamp()`**: deprecated no Python 3.12. Sinal: `\butc(now|fromtimestamp)\b` (pega também `default=datetime.utcnow`, passado sem parênteses). Moderno: `datetime.now(timezone.utc)` e `datetime.fromtimestamp(ts, timezone.utc)`; em default de coluna, `default=lambda: datetime.now(timezone.utc)`. Cuidado: o SQLite devolve datetimes sem fuso, e comparar com e sem fuso gera `TypeError`; padronize todas as comparações no mesmo formato. MEDIUM.
- **`Model.query.get(id)`, `session.query(Model).get(id)`**: legado no SQLAlchemy 2.x, com `LegacyAPIWarning`. Sinal: `\.query\.get\(|query\(\w+\)\.get\(`. Moderno: `db.session.get(Model, id)`. MEDIUM.
- **`Model.query.get_or_404(id)`**: interface legada do Flask-SQLAlchemy 3.x. Sinal: `\.query\.get_or_404\(`. Moderno: `db.get_or_404(Model, id)`. LOW.
- **`engine.execute(...)`, `connection.execute("SQL em string")`**: removidos no SQLAlchemy 2.0. Sinal: `engine\.execute\(`; e `\.execute\(\s*["']` sobre conexão do SQLAlchemy (não sobre cursor do `sqlite3`, que continua válido). Moderno: `with engine.connect() as conn: conn.execute(text("..."), params)`. MEDIUM.
- **`@app.before_first_request`**: removido no Flask 2.3. Sinal: `before_first_request`. Moderno: o código vai para `create_app()`, dentro de `with app.app_context():`. MEDIUM.
- **`flask.json.JSONEncoder`, `app.json_encoder`**: removidos no Flask 2.3. Sinal: `JSONEncoder|json_encoder`. Moderno: subclasse de `flask.json.provider.DefaultJSONProvider` atribuída a `app.json`. MEDIUM.
- **`_app_ctx_stack`, `_request_ctx_stack`**: removidos no Flask 3.0. Sinal: `_(app|request)_ctx_stack`. Moderno: `flask.g`, `current_app`, `request`. MEDIUM.
- **`send_file(attachment_filename=..., cache_timeout=...)`**: removidos no Flask 2.2. Sinal: `attachment_filename|cache_timeout`. Moderno: `download_name=`, `max_age=`. MEDIUM.
- **`werkzeug.urls` (`url_quote`, `url_encode`, ...)**: removido no Werkzeug 3.0. Sinal: `werkzeug\.urls`. Moderno: `urllib.parse`. MEDIUM.
- **`pkg_resources`**: deprecated no setuptools, com aviso no import. Sinal: `\bpkg_resources\b`. Moderno: `importlib.metadata`, `importlib.resources`. MEDIUM.
- **Módulos removidos da biblioteca padrão** (`distutils`, `imp`, `asynchat`, `asyncore`, `smtpd` no 3.12; `cgi`, `cgitb`, `telnetlib`, `crypt` no 3.13). Sinal: `^\s*(import|from)\s+(distutils|imp|asynchat|asyncore|smtpd|cgi|cgitb|telnetlib|crypt)\b`. Moderno: `setuptools`, `importlib`, `asyncio`, `aiosmtpd`, `email`. MEDIUM.
- **`logger.warn(...)`**: deprecated. Sinal: `\.warn\(` em arquivos Python. Moderno: `.warning(`. LOW.
- **Aliases de `unittest`** (`assertEquals`, `assertNotEquals`, `assertRegexpMatches`, `assertRaisesRegexp`): removidos no 3.12. Sinal: `assert(Equals|NotEquals|RegexpMatches|RaisesRegexp)\(`. Moderno: `assertEqual`, `assertNotEqual`, `assertRegex`, `assertRaisesRegex`. MEDIUM.

#### Node.js / Express

- **`new Buffer(...)`, `Buffer(...)`**: DEP0005, com aviso em tempo de execução. Sinal: `\bnew Buffer\(|(^|[^.\w])Buffer\(`. Moderno: `Buffer.from()`, `Buffer.alloc()`. MEDIUM.
- **`body-parser` separado para JSON e formulário**: embutido no Express desde a 4.16. Sinal: `require\(["']body-parser["']\)|bodyParser\.(json|urlencoded)\(`. Moderno: `express.json()`, `express.urlencoded({ extended: true })`, e remover a dependência. LOW. `bodyParser()` chamado sem método é deprecated de fato: sinal `bodyParser\(\)`, MEDIUM.
- **`req.param(nome)`**: deprecated no Express 4.11, removido no 5. Sinal: `req\.param\(`. Moderno: `req.params.x`, `req.query.x`, `req.body.x`. MEDIUM.
- **`res.send(status)`, `res.send(body, status)`, `res.json(status, body)`**: deprecated no 4, removidos no 5. Sinal: `res\.(send|json|jsonp)\(\s*\d{3}\s*[,)]|res\.(send|json)\([^)]*,\s*\d{3}\s*\)`. Moderno: `res.status(code).json(body)`, `res.sendStatus(code)`. MEDIUM.
- **`res.sendfile()`**: deprecated no 4.8, removido no 5. Sinal: `res\.sendfile\(`. Moderno: `res.sendFile()` (caminho absoluto ou opção `root`). MEDIUM.
- **`app.del()`**: removido no 5. Sinal: `\bapp\.del\(`. Moderno: `app.delete()`. MEDIUM.
- **`res.redirect(url, status)`**: deprecated no 4. Sinal: `res\.redirect\([^,()]+,\s*\d{3}\s*\)`. Moderno: `res.redirect(status, url)`. MEDIUM.
- **`util.isArray()` e demais `util.is*`**: removidos no Node 23. Sinal: `util\.is(Array|Boolean|Buffer|Date|Error|Function|Null|NullOrUndefined|Number|Object|Primitive|RegExp|String|Symbol|Undefined)\(`. Moderno: `Array.isArray`, `typeof`, `instanceof`. MEDIUM.
- **`crypto.createCipher()`, `crypto.createDecipher()`**: removidos no Node 22. Sinal: `create(Cipher|Decipher)\(`. Moderno: `createCipheriv()`/`createDecipheriv()` com IV aleatório. MEDIUM.
- **Callbacks do Mongoose** (`find`, `findOne`, `save`, `exec` com `function(err, ...)`): removidos no Mongoose 7. Sinal: `\.(find|findOne|findById|save|exec|updateOne|deleteOne)\([^)]*function\s*\(\s*err`. Moderno: `await`. MEDIUM.
- **`url.parse()`**: legado. Sinal: `\burl\.parse\(`. Moderno: `new URL(input, base)`. LOW.
- **`fs.exists()`**: deprecated só na documentação. Sinal: `\bfs\.exists\(`. Moderno: `fs.existsSync()` ou `fs.promises.access()`. LOW.
- **`require('querystring')`, `require('domain')`**: legados. Sinal: `require\(["'](querystring|domain)["']\)`. Moderno: `URLSearchParams`; tratamento de erro com async/await ou `AsyncLocalStorage`. LOW.

#### Padrões legados que não são DEP-01 sozinhos

- **Driver `sqlite3` do Node, só com callbacks:** a API não é deprecated. Vira ARC-05 quando há aninhamento; a correção embrulha os métodos em Promises (`util.promisify` ou um wrapper próprio) e usa async/await.
- **`var` e `function` com `self = this` ao lado de arrow functions:** QLT-07.
- **Interface `Model.query` do Flask-SQLAlchemy** (`filter_by`, `all`, `count`, exceto `get`): legada, mas sem aviso. Não reporte; no código novo da Fase 3, prefira `db.session.execute(db.select(Model).filter_by(...)).scalars()`.
