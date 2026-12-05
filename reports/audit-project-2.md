```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: ecommerce-api-legacy
Stack:   JavaScript (Node.js) + Express 4.22.1 (lockfile; manifesto ^4.18.2), sem ORM: SQL cru via sqlite3 5.1.7 (API de callbacks)
Files:   3 analyzed | ~180 lines of code
```

## Summary
CRITICAL: 6 | HIGH: 4 | MEDIUM: 6 | LOW: 6

## Findings

### [CRITICAL] Hardcoded Credentials (dbPass, paymentGatewayKey, senha de seed)
- **ID:** SEC-02
- **File:** `src/utils.js:2-5`; `src/AppManager.js:18`
- **Description:** O objeto `config` de `src/utils.js` traz segredos literais: `dbPass: "senh****"` (linha 3) e `paymentGatewayKey: "pk_l****"` (linha 4, formato de chave live de gateway), ao lado de `dbUser` (linha 2) e `smtpUser` (linha 5). O seed de `src/AppManager.js:18` cria o usuário `leonan@fullcycle.com.br` com uma senha fixa e trivial gravada no código.
- **Impact:** Qualquer pessoa com acesso ao repositório tem a chave de produção do gateway de pagamento e a senha do banco; os valores são iguais em todos os ambientes e só mudam com alteração de código.
- **Recommendation:** Criar `src/config` lendo `PORT`, `PAYMENT_GATEWAY_KEY` e afins de `process.env`, sem fallback literal para segredo; remover `dbUser`, `dbPass` e `smtpUser`, que nenhum código lê (QLT-06); o seed passa a gravar a senha com hash, lida de variável de ambiente ou gerada. (Playbook: configuração via variáveis de ambiente)

### [CRITICAL] Missing Authentication / Authorization (DELETE /api/users/:id, financial-report)
- **ID:** SEC-03
- **File:** `src/AppManager.js:80-129, 131-137`; `src/app.js:6-10`
- **Description:** Nenhuma rota verifica quem chama: não existe middleware de autenticação em `src/app.js:6-10` nem checagem no início dos handlers (zero ocorrências de `authorization`, `bearer`, `jwt`). `DELETE /api/users/:id` (`src/AppManager.js:131-137`) apaga qualquer usuário pelo id; `GET /api/admin/financial-report` (`src/AppManager.js:80-129`) devolve faturamento por curso e o nome de cada aluno.
- **Impact:** Um `curl -X DELETE /api/users/1` anônimo apaga o usuário 1; qualquer pessoa na rede lê a receita da empresa e a lista nominal de alunos e quanto cada um pagou.
- **Recommendation:** Criar um middleware `requireAdmin` que valida um token de administrador (lido de `ADMIN_TOKEN` no ambiente, comparado em tempo constante) no header `Authorization: Bearer`, aplicado às rotas `/api/admin/*` e `DELETE /api/users/:id`. (Playbook: middleware de autenticação e autorização)
- **Contract:** `GET /api/admin/financial-report` e `DELETE /api/users/:id` passam a responder 401 sem credencial e 403 com credencial inválida.
- **Severity note:** CRITICAL pela regra de Ajuste (rota que apaga dados); o relatório administrativo sozinho seria HIGH.

### [CRITICAL] Sensitive Data Exposure (número do cartão e chave do gateway em log)
- **ID:** SEC-04
- **File:** `src/AppManager.js:45`
- **Description:** O checkout grava no stdout o número completo do cartão e a chave do gateway: ``console.log(`Processando cartão ${cc} na chave ${config.paymentGatewayKey}`)``.
- **Impact:** Todo checkout deixa o PAN do cliente e a chave live do gateway nos logs da aplicação, acessíveis a quem lê logs ou ao agregador de logs; isso viola PCI DSS.
- **Recommendation:** Remover a chave do log e mascarar o cartão (`****4444`), usando um logger com nível. (Playbook: serialização com lista de campos permitidos (e logs mascarados))

### [CRITICAL] Insecure Password Storage (base64 truncado, senha padrão, seed em texto puro)
- **ID:** SEC-05
- **File:** `src/utils.js:17-23`; `src/AppManager.js:18, 68`
- **Description:** `badCrypto` (`src/utils.js:17-23`) repete 10.000 vezes os 2 primeiros caracteres do base64 da senha e devolve os 10 primeiros: o "hash" depende só dos 2 primeiros caracteres em base64, sem salt. No checkout, quando o cliente não envia `pwd`, é gravada uma senha padrão literal (`p || "1234****"`, `src/AppManager.js:68`). O seed grava a senha do usuário inicial em texto puro (`src/AppManager.js:18`).
- **Impact:** Senhas com o mesmo primeiro caractere e meio geram o mesmo valor, então o espaço de busca cai para algumas centenas de combinações; todo cliente que comprou sem enviar senha compartilha a mesma senha conhecida.
- **Recommendation:** Usar `crypto.scrypt` com salt aleatório por usuário (biblioteca padrão, sem dependência nova), formato `salt:hash`; sem `pwd`, gerar uma senha aleatória em vez da padrão; o seed grava a senha com o mesmo hash. (Playbook: hash de senha com algoritmo adaptativo)
- **Contract:** As senhas gravadas mudam de formato. Como o banco é em memória e o seed é refeito no boot, nenhum dado persistido é invalidado.

### [CRITICAL] Simulated Critical Decision (aprovação de pagamento pelo prefixo do cartão)
- **ID:** SEC-06
- **File:** `src/AppManager.js:45-48`; `src/utils.js:4`
- **Description:** O pagamento é "aprovado" por `cc.startsWith("4") ? "PAID" : "DENIED"` (`src/AppManager.js:46`), sem chamada a gateway algum: existe `paymentGatewayKey` (`src/utils.js:4`), mas nenhum cliente HTTP no projeto. O resultado libera matrícula e grava pagamento `PAID`.
- **Impact:** Qualquer cliente que envie um número começando com 4 ganha matrícula paga sem cobrança real.
- **Recommendation:** Isolar a cobrança atrás de uma interface `PaymentGateway` com `charge({ card, amount })`, injetada pelo composition root; a regra atual vira `FakePaymentGateway`, selecionada só por configuração explícita (`PAYMENT_GATEWAY=fake`, padrão em desenvolvimento), com aviso no boot, e o service deixa de decidir pelo cartão. (Playbook: isolar integração externa atrás de uma interface)

### [CRITICAL] God Class (AppManager)
- **ID:** ARC-01
- **File:** `src/AppManager.js:4-139`
- **Description:** A classe `AppManager`, com quase todo o código do projeto, concentra: conexão com o banco (`src/AppManager.js:7`); criação de schema e seed (`src/AppManager.js:10-23`); registro de rotas e HTTP (`src/AppManager.js:25-137`); regra de negócio, como decisão de pagamento e cálculo de receita (`src/AppManager.js:46, 108-110`); acesso a dados com SQL cru (`src/AppManager.js:37, 40, 50, 54, 57, 69, 83, 92, 104, 106, 133`); integração externa simulada (`src/AppManager.js:45-46`). Por isso ARC-02 (SQL e regra dentro das rotas) entra aqui como evidência.
- **Impact:** Nenhuma regra pode ser testada sem subir Express e SQLite juntos; qualquer mudança no checkout mexe no mesmo método que registra rotas e acessa o banco.
- **Recommendation:** Quebrar em camadas: `config/`, `database/` (conexão, schema, seed), `models/` (acesso a dados por entidade), `services/` (checkout, relatório, usuários), `controllers/`, `routes/`, `middlewares/` e um composition root. (Playbook: extrair model; extrair controller e service)

### [HIGH] Global Mutable State (globalCache, totalRevenue)
- **ID:** ARC-03
- **File:** `src/utils.js:9-10, 12-15, 25`; `src/AppManager.js:59`
- **Description:** `let globalCache = {}` e `let totalRevenue = 0` são estado de módulo exportado (`src/utils.js:25`). `logAndCache` escreve em `globalCache` a cada checkout (`src/utils.js:14`, chamado em `src/AppManager.js:59`), e o objeto cresce sem limite e nunca é lido.
- **Impact:** Vazamento de memória proporcional ao número de usuários que compram; o estado é por processo, então some no restart e diverge entre instâncias.
- **Recommendation:** Remover o cache global (ninguém o lê) e o `totalRevenue` morto; se um cache for necessário, ele vira uma dependência criada no composition root e injetada. (Playbook: remover estado global com injeção de dependência)

### [HIGH] Tight Coupling without Dependency Injection
- **ID:** ARC-04
- **File:** `src/AppManager.js:2, 7`
- **Description:** O construtor de `AppManager` cria a própria conexão `new sqlite3.Database(':memory:')` (`src/AppManager.js:7`) e importa `config` direto do módulo (`src/AppManager.js:2`); não há como receber outro banco ou outro gateway.
- **Impact:** Testes não conseguem substituir o banco nem o gateway de pagamento; trocar SQLite em memória por um arquivo ou outro motor exige editar a classe de negócio.
- **Recommendation:** Criar a conexão e o gateway no composition root (`src/app.js`) e passá-los por construtor para models e services. (Playbook: injeção de dependência pelo composition root)

### [HIGH] Callback Hell (checkout e relatório financeiro)
- **ID:** ARC-05
- **File:** `src/AppManager.js:26, 37-77, 83-128`
- **Description:** O checkout aninha 6 níveis de callbacks (`db.get` curso, `db.get` usuário, `db.run` usuário, `db.run` matrícula, `db.run` pagamento, `db.run` auditoria) e responde do nível mais profundo (`src/AppManager.js:60`). O relatório controla a conclusão à mão com contadores `coursesPending`/`enrPending` (`src/AppManager.js:86, 93, 97, 117, 120`) em 4 níveis. Há `const self = this` (`src/AppManager.js:26`) para alternar entre `function` e arrow.
- **Impact:** Erros se perdem entre níveis (ver ERR-02), e um erro no meio do relatório deixa a requisição pendurada para sempre, porque o contador nunca chega a zero.
- **Recommendation:** Embrulhar `db.get`, `db.all` e `db.run` em Promises num módulo de banco e reescrever services com async/await. (Playbook: callbacks para async/await)

### [HIGH] Missing Transaction / Referential Integrity (checkout e exclusão de usuário)
- **ID:** ARC-06
- **File:** `src/AppManager.js:12-16, 50-61, 69, 133`
- **Description:** O checkout grava em até 4 tabelas (`users`, `enrollments`, `payments`, `audit_logs`; `src/AppManager.js:69, 50, 54, 57`) sem `BEGIN`/`COMMIT`. O schema (`src/AppManager.js:12-16`) não declara `FOREIGN KEY`, e `DELETE FROM users` (`src/AppManager.js:133`) deixa matrículas e pagamentos órfãos, como a própria resposta da rota admite.
- **Impact:** Se o insert do pagamento falhar, fica uma matrícula sem pagamento (aluno matriculado de graça); após excluir um usuário, o relatório financeiro mostra alunos `Unknown` com receita contabilizada.
- **Recommendation:** Executar o checkout numa transação (`BEGIN`, `COMMIT`, `ROLLBACK` em erro); declarar `FOREIGN KEY ... ON DELETE CASCADE` com `PRAGMA foreign_keys = ON`, ou apagar pagamentos e matrículas do usuário na mesma transação do `DELETE`. (Playbook: transação explícita e integridade referencial)

### [MEDIUM] Schema and Seed Coupled to Application Code
- **ID:** ARC-07
- **File:** `src/AppManager.js:7, 10-23`; `src/app.js:9`
- **Description:** O caminho do banco (`':memory:'`) está fixo no construtor, e o DDL e o seed ficam em `initDb()` da mesma classe que atende as rotas, chamado no boot (`src/app.js:9`).
- **Impact:** Não dá para apontar o app para um arquivo de banco sem editar código; schema, seed e regra mudam juntos.
- **Recommendation:** Mover schema e seed para um módulo `database/` próprio, chamado pelo composition root, com o caminho do banco em `DB_PATH` (padrão `:memory:`, preservando o comportamento atual). (Playbook: configuração via variáveis de ambiente; extrair model (schema e seed num módulo de banco próprio))

### [MEDIUM] N+1 Query (relatório financeiro)
- **ID:** PRF-01
- **File:** `src/AppManager.js:89-106`
- **Description:** Para cada curso, uma query de matrículas (`src/AppManager.js:92`); para cada matrícula, uma query de usuário (`src/AppManager.js:104`) e uma de pagamento (`src/AppManager.js:106`).
- **Impact:** Com C cursos e M matrículas, o relatório faz 1 + C + 2M queries; com 10.000 matrículas, são mais de 20.000 consultas por requisição.
- **Recommendation:** Uma única query com `LEFT JOIN` de `courses`, `enrollments`, `users` e `payments`, agrupada em memória por curso. (Playbook: N+1 para JOIN ou eager loading)

### [MEDIUM] Unbounded Query / In-Memory Aggregation (receita somada em JS)
- **ID:** PRF-02
- **File:** `src/AppManager.js:83, 108-110`
- **Description:** O relatório carrega todos os cursos e todas as matrículas e soma a receita em JS (`courseData.revenue += payment.amount`), em vez de `SUM(...)` no banco.
- **Impact:** O custo do relatório cresce com o histórico inteiro de matrículas e pagamentos.
- **Recommendation:** Calcular `SUM(CASE WHEN status = 'PAID' THEN amount ELSE 0 END)` por curso no banco, mantendo o formato de saída. (Playbook: agregação no banco e paginação opcional)

### [MEDIUM] Decentralized Error Handling
- **ID:** ERR-01
- **File:** `src/AppManager.js:35, 38, 41, 48, 51, 55, 70, 84`; `src/app.js:10-12`
- **Description:** Cada handler responde erro com um texto próprio (`"Erro DB"`, `"Erro Matrícula"`, `"Erro Pagamento"`) via `res.send`, enquanto os sucessos usam `res.json`; não há middleware de erro registrado em `src/app.js` depois das rotas. Em `src/AppManager.js:38`, erro de banco e curso inexistente viram o mesmo 404.
- **Impact:** Clientes recebem formatos diferentes para erro e sucesso; uma falha de banco é reportada como "Curso não encontrado".
- **Recommendation:** Services lançam erros tipados (`NotFoundError`, `ValidationError`, `PaymentDeclinedError`) e um middleware central traduz para status e corpo, preservando os status atuais. (Playbook: error handler central)

### [MEDIUM] Swallowed Exceptions
- **ID:** ERR-02
- **File:** `src/AppManager.js:57, 92, 104, 106, 133`
- **Description:** O erro do insert em `audit_logs` é ignorado e a resposta de sucesso sai assim mesmo (`src/AppManager.js:57`); nos callbacks do relatório, `err` nunca é lido (`src/AppManager.js:92, 104, 106`) e `enrollments.length` explode se a query falhar; o `DELETE` ignora `err` e sempre responde sucesso (`src/AppManager.js:133`).
- **Impact:** Um erro de banco no relatório lança `TypeError` dentro do callback do sqlite3, fora do Express, e derruba o processo inteiro; uma exclusão que falhou é anunciada como feita.
- **Recommendation:** Propagar todo erro de banco (com async/await, `await` rejeita) até o error handler central. (Playbook: error handler central (exceções específicas e propagação))

### [MEDIUM] Missing Input Validation (checkout e id de usuário)
- **ID:** QLT-01
- **File:** `src/AppManager.js:29-35, 46, 132`
- **Description:** O checkout só testa presença de `usr`, `eml`, `c_id` e `card` (`src/AppManager.js:35`); não valida tipos nem formato. `card` enviado como número chega a `cc.startsWith` (`src/AppManager.js:46`); o `:id` do `DELETE` não é validado (`src/AppManager.js:132`).
- **Impact:** `"card": 4111222233334444` (número) lança `TypeError` dentro do callback do sqlite3 e derruba o processo; emails inválidos e `c_id` não numérico são aceitos.
- **Recommendation:** Validar na borda (controller): strings não vazias para `usr` e `eml` (formato de email), `c_id` inteiro positivo, `card` string de dígitos, `pwd` opcional string; `:id` inteiro positivo; responder 400 como hoje. (Playbook: validação de entrada na borda)

### [LOW] Disorganized Routing / Middleware Misuse
- **ID:** ARC-08
- **File:** `src/AppManager.js:25-137`; `src/app.js:10`
- **Description:** As três rotas são registradas dentro do método `setupRoutes(app)` da classe de negócio, misturando domínios (checkout, relatório admin, usuários) num só lugar.
- **Impact:** Não há onde aplicar middleware por grupo de rotas (autenticação só nas rotas admin, por exemplo).
- **Recommendation:** Um `express.Router()` por domínio (`checkout`, `admin`, `users`) montado no composition root, com o middleware de autenticação aplicado por router. (Playbook: rotas por domínio (Blueprint / Router) com middlewares)

### [LOW] Print / Console as Logging
- **ID:** QLT-03
- **File:** `src/app.js:13`; `src/AppManager.js:45`; `src/utils.js:13`
- **Description:** `console.log` é o único mecanismo de log, sem nível nem formato; o caso de `src/AppManager.js:45` também expõe dados (SEC-04).
- **Impact:** Não dá para filtrar por nível nem desligar logs de debug em produção.
- **Recommendation:** Um logger mínimo com níveis configurado no composition root e injetado. (Playbook: logging configurado no composition root)

### [LOW] Magic Numbers and Strings
- **ID:** QLT-04
- **File:** `src/AppManager.js:46, 48, 68, 108`; `src/utils.js:19, 22`
- **Description:** Prefixo `"4"` e os status `"PAID"`/`"DENIED"` espalhados como literais (`src/AppManager.js:46, 48, 108`); senha padrão literal (`src/AppManager.js:68`); `10000` e `10` em `badCrypto` (`src/utils.js:19, 22`).
- **Impact:** Mudar um status exige caçar strings em vários pontos; um erro de digitação passa sem aviso.
- **Recommendation:** Constantes `PAYMENT_STATUS.PAID`/`DENIED` num módulo de domínio; o prefixo fica dentro do `FakePaymentGateway`. (Playbook: constantes nomeadas)

### [LOW] Poor Naming
- **ID:** QLT-05
- **File:** `src/AppManager.js:29-33, 89`; `src/utils.js:17`
- **Description:** Variáveis `u`, `e`, `p`, `cid`, `cc` (`src/AppManager.js:29-33`) e `c` (`src/AppManager.js:89`); função chamada `badCrypto` (`src/utils.js:17`). Os campos do body (`usr`, `eml`, `pwd`, `c_id`, `card`) também são crípticos, mas fazem parte do contrato.
- **Impact:** O leitor precisa voltar à leitura do body para saber o que cada variável guarda.
- **Recommendation:** Renomear só as variáveis internas (`name`, `email`, `password`, `courseId`, `cardNumber`), mantendo os campos do body. (Playbook: limpeza de legibilidade)

### [LOW] Dead Code and Unused Imports
- **ID:** QLT-06
- **File:** `src/AppManager.js:2`; `src/utils.js:2, 3, 5, 10, 25`
- **Description:** `totalRevenue` é importado em `src/AppManager.js:2` e nunca usado, e nunca é escrito em `src/utils.js:10`; `globalCache` é exportado (`src/utils.js:25`) e ninguém o importa; `config.dbUser`, `config.dbPass` e `config.smtpUser` (`src/utils.js:2, 3, 5`) nunca são lidos.
- **Impact:** Sugerem integrações (SMTP, banco com usuário e senha) que não existem e mantêm segredos no código sem uso algum.
- **Recommendation:** Remover os nomes e chaves não usados. (Playbook: limpeza de legibilidade (remover código morto))

### [LOW] Verbose or Inconsistent Code
- **ID:** QLT-07
- **File:** `src/AppManager.js:26, 37, 83, 92`
- **Description:** `const self = this` (`src/AppManager.js:26`) convive com arrow functions que usam `this`; `SELECT *` em `src/AppManager.js:37, 83, 92`; `let` em variáveis nunca reatribuídas (`src/AppManager.js:29-33`).
- **Impact:** Estilos misturados confundem sobre qual `this` está em uso em cada callback.
- **Recommendation:** Selecionar só as colunas usadas, `const` por padrão e async/await sem `self`. (Playbook: limpeza de legibilidade)

## Catalog coverage
- **Deprecated APIs:** none found, checked against Node.js 22.14.0 (local, versão não declarada no manifesto), Express 4.22.1 (lockfile), sqlite3 5.1.7 (lockfile). `Buffer.from` (`src/utils.js:20`) já é a forma moderna; o driver `sqlite3` só com callbacks não é deprecated e foi tratado em ARC-05.
- **Checked, no occurrence:** SEC-01 (todas as queries usam placeholders `?`), SEC-07 (`app.listen(porta)` sem host, padrão do Node), SEC-08, ARC-02 (absorvido por ARC-01, pois todo o sistema está numa classe), QLT-02 (só blocos repetidos de 3 linhas, abaixo do critério).

```text
================================
Total: 22 findings
================================
```
