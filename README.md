# Criação de Skills — Refatoração Arquitetural Automatizada

Ao longo do curso você aprendeu o que são Skills e como elas permitem que um agente de IA atue como um especialista em tarefas específicas. Agora imagine o seguinte cenário: você herdou 3 projetos legados com problemas de arquitetura, segurança e qualidade de código. Revisar e corrigir tudo manualmente levaria dias.

Neste desafio, você vai criar uma Skill que automatiza esse processo — analisando, auditando e refatorando qualquer projeto para o padrão MVC, independente da tecnologia.

## Objetivo

Você deve entregar uma Skill capaz de:

- Analisar uma codebase detectando linguagem, framework e arquitetura atual
- Identificar anti-patterns e code smells, classificando por severidade com arquivo e linha exatos
- Gerar um relatório de auditoria estruturado com todos os achados
- Refatorar o projeto para o padrão MVC (Model-View-Controller), eliminando os problemas encontrados
- Validar o resultado garantindo que a aplicação continua funcionando após as mudanças

A skill deve ser agnóstica de tecnologia, funcionando com diferentes linguagens e frameworks.

## Contexto

### Definição de Severidades

Para padronizar a sua auditoria e os relatórios gerados pela IA, utilize a seguinte escala de classificação baseada em problemas de MVC e SOLID:

- **CRITICAL:** Falhas graves de arquitetura ou segurança que impedem o funcionamento correto, expõem dados sensíveis (ex: credenciais hardcoded, SQL Injection) ou violam completamente a separação de responsabilidades (ex: "God Class" contendo banco de dados, lógicas complexas e roteamento no mesmo arquivo).
- **HIGH:** Fortes violações do padrão MVC ou princípios SOLID que dificultam muito a manutenção e testes (ex: lógicas de negócio pesadas presas dentro de Controllers, forte acoplamento sem Injeção de Dependência, ou uso de estado global mutável em toda a aplicação).
- **MEDIUM:** Problemas de padronização, duplicação de código ou gargalos de performance moderada (ex: Queries N+1 no banco de dados, uso inadequado de middlewares, validações ausentes nas rotas).
- **LOW:** Melhorias de legibilidade, nomenclatura de variáveis ruins, ou "magic numbers" soltos pelo código.

### Exemplo de Uso no CLI

```bash
# Executar a skill no projeto com problemas
cd code-smells-project
claude "/refactor-arch"
```

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      Python
Framework:      Flask 3.1.1
Dependencies:  flask-cors
Domain:        E-commerce API (produtos, pedidos, usuários)
Architecture:  Monolítica — tudo em 4 arquivos, sem separação de camadas
Source files:  4 files analyzed
DB tables:     produtos, usuarios, pedidos, itens_pedido
================================
```

```
================================
ARCHITECTURE AUDIT REPORT
================================
Project: code-smells-project
Stack:   Python + Flask
Files:   4 analyzed | ~800 lines of code

## Summary
CRITICAL: 4 | HIGH: 5 | MEDIUM: 2 | LOW: 3

## Findings

### [CRITICAL] God Class / God Method
File: models.py:1-350
Description: Arquivo único contém toda lógica de negócio, queries SQL, validação e formatação para 4 domínios diferentes.
Impact: Impossível testar em isolamento, qualquer mudança afeta tudo.
Recommendation: Separar em models e controllers por domínio.

### [CRITICAL] Hardcoded Credentials
File: app.py:8
Description: SECRET_KEY hardcoded como 'minha-chave-super-secreta-123'
...

================================
Total: 14 findings
================================

Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

```
[... refatoração executada ...]

================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
src/
├── config/settings.py
├── models/
│   ├── produto_model.py
│   └── usuario_model.py
├── views/
│   └── routes.py
├── controllers/
│   ├── produto_controller.py
│   └── pedido_controller.py
├── middlewares/error_handler.py
└── app.py (composition root)

## Validation
  ✓ Application boots without errors
  ✓ All endpoints respond correctly
  ✓ Zero anti-patterns remaining
================================
```

## Tecnologias obrigatórias

- **Ferramenta:** uma das três opções abaixo (não são aceitas outras ferramentas):
  - Claude Code
  - Gemini CLI
  - OpenAI Codex
- **Recurso:** Custom Skills (ou o equivalente na ferramenta escolhida)
- **Formato dos arquivos de referência:** Markdown
- **Projetos-alvo:** Python/Flask (2 projetos) e Node.js/Express (1 projeto) (fornecidos no repositório base)

> **Nota sobre a ferramenta:** Os exemplos deste documento usam o Claude Code (`.claude/skills/`) como referência, pois é a ferramenta utilizada no curso. Se você optar por Gemini CLI ou Codex, adapte o nome da pasta e o comando de invocação conforme a convenção dela — o conceito de skill e a estrutura interna (SKILL.md + arquivos de referência) permanecem os mesmos.

## Requisitos

### 1. Análise Manual dos Projetos

Antes de criar a skill, você deve entender os problemas que ela vai resolver.

**Tarefas:**

- Analisar o projeto `code-smells-project/` (Python/Flask — API de E-commerce)
- Analisar o projeto `ecommerce-api-legacy/` (Node.js/Express — LMS API com fluxo de checkout)
- Analisar o projeto `task-manager-api/` (Python/Flask — API de Task Manager)

Para cada projeto, identificar e documentar no mínimo 5 problemas, incluindo pelo menos:

- 1 de severidade CRITICAL ou HIGH
- 2 de severidade MEDIUM
- 2 de severidade LOW

Documentar os achados na seção "Análise Manual" do seu `README.md`

> **Dica:** Não precisa encontrar todos os problemas — foque nos que têm maior impacto arquitetural. Use os projetos como insumo para entender quais padrões sua skill precisa detectar.

> **Por que 3 projetos?** Dois são Python/Flask (com níveis de organização diferentes) e um é Node.js/Express. Sua skill precisa funcionar nos 3 para provar que é verdadeiramente agnóstica de tecnologia — lidando tanto com código completamente desestruturado quanto com projetos que já possuem alguma separação de camadas.

### 2. Criação da Skill

Agora que você conhece os problemas, crie uma skill que os detecte, gere um relatório de auditoria e corrija automaticamente.

**Tarefas:**

Criar a skill dentro do projeto `code-smells-project/` e implementar o SKILL.md com 3 fases sequenciais:

- **Fase 1 — Análise:** Detectar stack, mapear arquitetura atual, imprimir resumo
- **Fase 2 — Auditoria:** Cruzar código contra catálogo de anti-patterns, gerar relatório, pedir confirmação
- **Fase 3 — Refatoração:** Reestruturar para o padrão MVC, validar que funciona

Criar arquivos de referência em Markdown que forneçam à skill o conhecimento necessário para executar as 3 fases. Os arquivos devem cobrir **obrigatoriamente** as seguintes áreas de conhecimento:

| Área de conhecimento | O que deve conter |
|---|---|
| Análise de projeto | Heurísticas para detecção de linguagem, framework, banco de dados e mapeamento de arquitetura |
| Catálogo de anti-patterns | Anti-patterns com sinais de detecção e classificação de severidade |
| Template de relatório | Formato padronizado do relatório de auditoria (Fase 2) |
| Guidelines de arquitetura | Regras do padrão MVC alvo (camadas Models, Views/Routes e Controllers, responsabilidades de cada uma) |
| Playbook de refatoração | Padrões concretos de transformação para cada anti-pattern (com exemplos de código) |

> **Nota:** Você tem liberdade para organizar os arquivos de referência como preferir — pode usar os nomes e a quantidade de arquivos que fizer sentido para sua skill. O importante é que todas as 5 áreas de conhecimento estejam cobertas. O nome da skill (`refactor-arch`) e o arquivo `SKILL.md` são obrigatórios e não devem ser alterados. O path da skill segue a convenção da ferramenta escolhida (no Claude Code, por exemplo, é `.claude/skills/refactor-arch/`).

**Requisitos da skill:**

- Deve ser agnóstica de tecnologia — deve funcionar corretamente nos 3 projetos fornecidos, independente da stack ou nível de organização
- O catálogo de anti-patterns deve conter no mínimo 8 anti-patterns com severidade distribuída (CRITICAL, HIGH, MEDIUM, LOW)
- O catálogo deve incluir detecção de APIs deprecated — identificar uso de APIs obsoletas e recomendar o equivalente moderno
- O playbook deve ter no mínimo 8 padrões de transformação com exemplos de código antes/depois
- A Fase 2 deve pausar e pedir confirmação antes de modificar qualquer arquivo
- A Fase 3 deve validar o resultado (boot da aplicação + endpoints funcionando)

### 3. Execução da Skill

Execute sua skill nos 3 projetos e valide que ela funciona em todas as stacks.

#### Projeto 1 — code-smells-project (Python/Flask)

Invocar a skill no Claude Code:

```bash
claude "/refactor-arch"
```

> **Nota:** O comando acima é o exemplo com Claude Code. Se você estiver usando Gemini CLI ou Codex, utilize o comando equivalente para invocar uma skill na sua ferramenta.

- Verificar que a Fase 1 detecta corretamente a stack e imprime o resumo
- Verificar que a Fase 2 encontra no mínimo 5 dos problemas documentados na sua análise manual
- Confirmar a execução da Fase 3
- Verificar que a Fase 3:
  - Cria a estrutura de diretórios baseada em MVC
  - A aplicação inicia sem erros
  - Os endpoints originais continuam respondendo
- Salvar o relatório de auditoria (output da Fase 2) em `reports/audit-project-1.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 2 — ecommerce-api-legacy (Node.js/Express)

Prove que sua skill é reutilizável em outro projeto de backend, mas com stack diferente.

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `ecommerce-api-legacy/`
- Invocar a skill:

```bash
cd ../ecommerce-api-legacy
claude "/refactor-arch"
```

- Verificar que as 3 fases executam corretamente neste projeto
- Salvar o relatório em `reports/audit-project-2.md`
- Commitar o código refatorado do projeto no repositório

#### Projeto 3 — task-manager-api (Python/Flask)

Agora o teste com um projeto Python/Flask que já possui alguma organização de camadas (models, routes, services, utils).

- Copiar a pasta `.claude/skills/refactor-arch/` para dentro de `task-manager-api/`
- Invocar a skill:

```bash
cd ../task-manager-api
claude "/refactor-arch"
```

- Verificar que:
  - A Fase 1 detecta corretamente Python/Flask como stack e identifica o domínio de Task Manager
  - A Fase 2 identifica problemas mesmo em um projeto parcialmente organizado
  - A Fase 3 melhora a estrutura sem quebrar a aplicação (todos os endpoints devem continuar respondendo)
- Salvar o relatório em `reports/audit-project-3.md`
- Commitar o código refatorado do projeto no repositório

> **Nota:** Este projeto já possui alguma separação de camadas, mas isso não significa que a arquitetura está adequada. A skill deve identificar tanto problemas de código (segurança, performance, qualidade) quanto oportunidades de melhoria arquitetural. Se houver mudanças estruturais necessárias, a skill deve propô-las e executá-las.

#### Validação

Para cada projeto refatorado, valide o seguinte checklist:

```markdown
## Checklist de Validação

### Fase 1 — Análise
- [ ] Linguagem detectada corretamente
- [ ] Framework detectado corretamente
- [ ] Domínio da aplicação descrito corretamente
- [ ] Número de arquivos analisados condiz com a realidade

### Fase 2 — Auditoria
- [ ] Relatório segue o template definido nos arquivos de referência
- [ ] Cada finding tem arquivo e linhas exatos
- [ ] Findings ordenados por severidade (CRITICAL → LOW)
- [ ] Mínimo de 5 findings identificados
- [ ] Detecção de APIs deprecated incluída (se aplicável)
- [ ] Skill pausa e pede confirmação antes da Fase 3

### Fase 3 — Refatoração
- [ ] Estrutura de diretórios segue padrão MVC
- [ ] Configuração extraída para módulo de config (sem hardcoded)
- [ ] Models criados para abstrair dados
- [ ] Views/Routes separadas para visualização ou roteamento
- [ ] Controllers concentram o fluxo da aplicação
- [ ] Error handling centralizado
- [ ] Entry point claro
- [ ] Aplicação inicia sem erros
- [ ] Endpoints originais respondem corretamente
```

> **Dica:** Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Entregável

Repositório público no GitHub (fork do repositório base) contendo:

- Skill completa em `.claude/skills/refactor-arch/` (dentro dos 3 projetos)
- Código refatorado dos 3 projetos (resultado da execução da Fase 3, commitado no repositório)
- Relatórios de auditoria em `reports/` (3 arquivos)
- `README.md` atualizado

### Estrutura do repositório

Faça um fork do repositório base contendo os três projetos com code smells.

> **Nota:** A estrutura abaixo usa Claude Code como exemplo (`.claude/skills/`). Se estiver usando outra ferramenta, adapte os caminhos conforme a convenção dela.

```
desafio-skills/
├── README.md                              # Sua documentação
│
├── code-smells-project/                   # Projeto 1 — Python/Flask (API de E-commerce)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← SUA SKILL AQUI
│   │           ├── SKILL.md
│   │           └── (arquivos de referência)
│   ├── app.py
│   ├── controllers.py
│   ├── models.py
│   ├── database.py
│   └── requirements.txt
│
├── ecommerce-api-legacy/                  # Projeto 2 — Node.js/Express (LMS API com checkout)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── src/
│   │   ├── app.js
│   │   ├── AppManager.js
│   │   └── utils.js
│   ├── api.http
│   └── package.json
│
├── task-manager-api/                      # Projeto 3 — Python/Flask (API de Task Manager)
│   ├── .claude/
│   │   └── skills/
│   │       └── refactor-arch/             # ← CÓPIA DA SKILL
│   │           └── ...
│   ├── app.py
│   ├── database.py
│   ├── seed.py
│   ├── requirements.txt
│   ├── models/
│   ├── routes/
│   ├── services/
│   └── utils/
│
└── reports/                               # Relatórios gerados
    ├── audit-project-1.md                 # Saída da Fase 2 no projeto 1
    ├── audit-project-2.md                 # Saída da Fase 2 no projeto 2
    └── audit-project-3.md                 # Saída da Fase 2 no projeto 3
```

**O que você vai criar:**

- `.claude/skills/refactor-arch/` — A skill completa (SKILL.md + arquivos de referência)
- Código refatorado dos 3 projetos — resultado da execução da Fase 3, commitado no repositório
- `reports/audit-project-{1,2,3}.md` — Relatório de auditoria de cada projeto
- `README.md` — Documentação do seu processo

**O que já vem pronto:**

- `code-smells-project/` — API de E-commerce Python/Flask com code smells intencionais
- `ecommerce-api-legacy/` — LMS API Node.js/Express (com fluxo de checkout) e problemas de implementação
- `task-manager-api/` — API de Task Manager Python/Flask com organização parcial e problemas de segurança/qualidade

> **Dica:** Cada projeto contém problemas intencionais de diferentes severidades (CRITICAL, HIGH, MEDIUM, LOW), incluindo falhas de segurança, violações arquiteturais e problemas de qualidade de código. Parte do desafio é identificá-los por conta própria através da análise manual do código.

### README.md deve conter

**A) Seção "Análise Manual":**

- Lista dos problemas identificados manualmente em cada projeto
- Classificação por severidade
- Justificativa de por que cada problema é relevante

**B) Seção "Construção da Skill":**

- Decisões de design: como estruturou o SKILL.md e os arquivos de referência
- Quais anti-patterns incluiu no catálogo e por quê
- Como garantiu que a skill é agnóstica de tecnologia
- Desafios encontrados e como resolveu

**C) Seção "Resultados":**

- Resumo dos relatórios de auditoria dos 3 projetos (quantos findings por severidade em cada)
- Comparação antes/depois da estrutura de cada projeto
- Checklist de validação preenchido para cada projeto
- Screenshots ou logs mostrando as aplicações rodando após refatoração
- Observações sobre como a skill se comportou em stacks diferentes

**D) Seção "Como Executar":**

- Pré-requisitos (a ferramenta escolhida — Claude Code, Gemini CLI ou Codex — instalada e configurada)
- Comandos para executar a skill em cada projeto
- Como validar que a refatoração funcionou

### Ordem de execução sugerida

**1. Analisar os projetos manualmente**

Leia o código dos três projetos e documente os problemas encontrados.

**2. Criar a skill**

Escreva o SKILL.md e os arquivos de referência.

**3. Executar nos 3 projetos**

```bash
# Projeto 1
cd code-smells-project
claude "/refactor-arch"

# Projeto 2
cd ../ecommerce-api-legacy
claude "/refactor-arch"

# Projeto 3
cd ../task-manager-api
claude "/refactor-arch"
```

Salve a saída da Fase 2 de cada projeto em `reports/audit-project-{1,2,3}.md`.

**4. Iterar**

Se a skill não detectou problemas suficientes ou a refatoração falhou, ajuste os arquivos de referência e execute novamente. É normal precisar de 2-4 iterações.

## Critérios de Aceite

A skill deve atingir os seguintes mínimos em **todos os 3 projetos**:

| Critério | Requisito |
|---|---|
| Fase 1 detecta stack corretamente | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 encontra >= 5 findings | OBRIGATÓRIO (3/3 projetos) |
| Fase 2 inclui pelo menos 1 CRITICAL ou HIGH | OBRIGATÓRIO (3/3 projetos) |
| Fase 3 aplicação funciona após refatoração | OBRIGATÓRIO (3/3 projetos) |

**IMPORTANTE:** Todos os critérios devem ser atingidos nos 3 projetos, não apenas em um!

> **Sobre o projeto 3 (task-manager-api):** Este projeto já possui alguma organização. "aplicação funciona" significa que a API inicia sem erros e todos os endpoints continuam respondendo corretamente.

## Referências

- [Claude Code: Skills](https://docs.anthropic.com/en/docs/claude-code/skills) — Documentação oficial sobre como criar e estruturar Skills
- [Claude Code: Overview](https://docs.anthropic.com/en/docs/claude-code/overview) — Visão geral do Claude Code e suas capacidades
- [The Complete Guide to Building Skills for Claude (PDF)](https://resources.anthropic.com/hubfs/The-Complete-Guide-to-Building-Skill-for-Claude.pdf) — Guia completo da Anthropic sobre construção de Skills
- [Equipping Agents for the Real World with Agent Skills](https://claude.com/blog/equipping-agents-for-the-real-world-with-agent-skills) — Blog oficial da Anthropic sobre Agent Skills

---

## Dicas Finais

- **Comece pela análise manual** — entender os problemas profundamente é essencial para criar uma skill que os detecte.
- **O SKILL.md é um prompt** — ele instrui o agente sobre o que fazer, enquanto os arquivos de referência fornecem o conhecimento de domínio.
- **Seja específico nos sinais de detecção** — "código ruim" não ajuda; "query SQL dentro de loop for" é acionável.
- **Teste incrementalmente** — não tente criar a skill perfeita de primeira.
- **A skill deve ser copiável** — se ela só funciona em um projeto específico, está acoplada demais. Teste nos 3 projetos para validar.
- **Projetos diferentes exigem adaptação** — a Fase 3 de um projeto já parcialmente organizado não vai ter as mesmas transformações de um monolito. Sua skill deve se adaptar ao contexto.
- **Pedir confirmação na Fase 2 é obrigatório** — o humano deve revisar o relatório antes de qualquer modificação.
- **Consulte as referências do curso** — revise a documentação oficial da ferramenta escolhida e os materiais das aulas para relembrar a estrutura e anatomia de uma skill.

---

# Documentação da Entrega

## A) Análise Manual

A análise foi feita pela leitura do código dos três projetos, antes da construção da skill. A seleção priorizou o que tem maior impacto em segurança e arquitetura, com alguns itens MEDIUM e LOW para cobrir a escala de severidade do enunciado.

| Projeto | CRITICAL | HIGH | MEDIUM | LOW | Total |
|---|:-:|:-:|:-:|:-:|:-:|
| code-smells-project | 5 | 1 | 2 | 2 | 10 |
| ecommerce-api-legacy | 4 | 1 | 2 | 2 | 9 |
| task-manager-api | 3 | 2 | 2 | 2 | 9 |

### Projeto 1: code-smells-project (Python/Flask)

API de e-commerce com produtos, usuários e pedidos. São apenas 4 arquivos (`app.py`, `controllers.py`, `models.py`, `database.py`), sem separação real entre as camadas.

1. **[CRITICAL] SQL Injection**: `models.py:28, 47-50, 109-111, 126-129, 289-297` (além de outras queries do mesmo arquivo)
   Todas as queries são montadas concatenando strings com dados do request. No login (`models.py:110`), o valor `' OR '1'='1` permite entrar sem senha. A correção é usar queries parametrizadas.

2. **[CRITICAL] SECRET_KEY e senhas no código**: `app.py:7`, `database.py:5`, `database.py:76-78`
   A secret key está fixa no `app.py` e as senhas dos usuários de seed estão no `database.py`. Esses valores ficam no repositório e são os mesmos em qualquer ambiente; deveriam vir de variáveis de ambiente.

3. **[CRITICAL] Rotas administrativas sem autenticação**: `app.py:47-57` (`/admin/reset-db`) e `app.py:59-78` (`/admin/query`)
   É o problema mais grave do projeto. Qualquer cliente pode apagar o banco ou enviar um SQL arbitrário no body para ser executado. Além disso, há acesso a banco direto no arquivo de rotas.

4. **[CRITICAL] Dados sensíveis nas respostas**: `controllers.py:285-289` e `models.py:83, 99`
   O `/health` retorna a secret key, o caminho do banco e o estado do debug. As rotas de usuário retornam a senha junto com os demais dados.

5. **[CRITICAL] Senhas em texto puro**: `models.py:110` e `models.py:126-129`
   A senha é gravada como chega e o login compara o valor direto no SQL. Um vazamento do banco expõe todas as senhas. O `werkzeug.security`, que já acompanha o Flask, resolve o problema.

6. **[HIGH] Regra de negócio espalhada entre as camadas**: `models.py:133-169`, `models.py:256-262`, `controllers.py:24-62`, `controllers.py:208-210`
   O `criar_pedido` valida estoque, calcula o total e baixa o estoque na mesma função do model. O desconto do relatório também está no model, a validação de produto está no controller e o "envio" de email/SMS/push é um `print` dentro do controller. Nenhuma dessas regras pode ser testada isoladamente.

7. **[MEDIUM] Query N+1 na listagem de pedidos**: `models.py:171-201` e `models.py:203-233`
   Após buscar os pedidos, é feita uma query para os itens de cada pedido e outra para o nome de cada produto. O custo cresce junto com o volume de dados; um JOIN resolve.

8. **[MEDIUM] Tratamento de erro repetido**: `controllers.py:10-12, 21-22, 60-62` (e demais funções do arquivo)
   Cada função repete o mesmo `try/except` retornando `str(e)` ao cliente, o que expõe detalhes internos. Falta um error handler centralizado.

9. **[LOW] `print` no lugar de logging**: `controllers.py:8, 11, 57, 61, 106`, `app.py:56, 83-86`
   Sem nível nem formato, as mensagens se misturam no console.

10. **[LOW] Números e strings mágicos**: `models.py:257-262`, `controllers.py:47-50, 52, 242`
    As faixas de desconto (10000, 5000, 1000 com 10%, 5% e 2%), as categorias e os status válidos estão escritos diretamente no código.

### Projeto 2: ecommerce-api-legacy (Node.js/Express)

API de cursos (LMS) com fluxo de checkout. São 3 arquivos em `src/`, com quase toda a lógica concentrada em uma única classe.

1. **[CRITICAL] Credenciais de produção no código**: `utils.js:1-7`
   Senha do banco, usuário de SMTP e uma chave `pk_live_` do gateway de pagamento estão em um objeto `config` fixo.

2. **[CRITICAL] God Class**: `AppManager.js:4-139`
   O `AppManager` cria o banco, define o schema, faz o seed, registra as rotas, processa o pagamento, gera o relatório financeiro e remove usuários. Na prática, o sistema inteiro está em uma classe.

3. **[CRITICAL] Hash de senha falso**: `utils.js:17-23` e `AppManager.js:68`
   O `badCrypto` apenas repete trechos de base64 e corta o resultado em 10 caracteres; não é um hash. Quando o usuário não envia senha, o código usa "123456".

4. **[CRITICAL] Aprovação de pagamento simulada na rota**: `AppManager.js:45-48`
   O pagamento é aprovado sempre que o número do cartão começa com "4" (`cc.startsWith("4")`), sem validação e sem chamada ao gateway, embora exista uma chave `pk_live_` no config. Qualquer cliente consegue concluir a matrícula em um curso pago sem pagar. Falta uma camada de gateway de pagamento separada da rota.

5. **[HIGH] Callback hell no checkout**: `AppManager.js:28-78` e `AppManager.js:80-129`
   São cerca de 6 níveis de callbacks aninhados, com toda a regra de negócio dentro da rota. Alguns erros não são tratados, como o `err` do audit log na linha 57.

6. **[MEDIUM] N+1 no relatório financeiro**: `AppManager.js:83-128`
   Para cada curso são buscadas as matrículas e, para cada matrícula, o usuário e o pagamento. O fim do processamento é controlado por contadores manuais.

7. **[MEDIUM] Tratamento de erro inconsistente**: `AppManager.js:38-41, 51, 55, 70`
   Cada rota monta o próprio `res.status(500).send("...")` e o `app.js` não registra middleware de erro.

8. **[LOW] Nomes de variáveis pouco claros**: `AppManager.js:29-33`
   `u`, `e`, `p`, `cid` e `cc` não indicam o que representam e dificultam a leitura.

9. **[LOW] Valores mágicos**: `utils.js:19, 22` e `AppManager.js:46-48`
   As 10000 iterações e o corte em 10 caracteres do `badCrypto`, assim como os status "PAID"/"DENIED", são valores soltos no código, sem constantes nomeadas.

### Projeto 3: task-manager-api (Python/Flask)

API de tarefas com usuários, categorias e relatórios. O projeto já está dividido em `models/`, `routes/`, `services/` e `utils/`, mas a divisão é mais de pastas do que de responsabilidades.

1. **[CRITICAL] Senha com MD5**: `models/user.py:29, 32`
   MD5 sem salt não é adequado para armazenar senhas.

2. **[CRITICAL] Hash da senha retornado pela API**: `models/user.py:21`
   O `to_dict()` inclui o campo `password` e é usado no GET de usuário, no cadastro, na atualização e no login (`routes/user_routes.py:33, 85-86, 129, 209`).

3. **[CRITICAL] Segredos no código**: `app.py:11, 13` e `services/notification_service.py:7-10`
   Secret key, URI do banco e usuário/senha do SMTP estão fixos no código.

4. **[HIGH] Lógica dentro das rotas**: `routes/task_routes.py:11-63`, `routes/report_routes.py:12-101`, `routes/user_routes.py:153-183`
   Apesar de existirem `models` e `services`, são as rotas que montam o JSON, calculam o atraso das tarefas e geram o relatório inteiro.

5. **[HIGH] NotificationService acoplado**: `services/notification_service.py:4-25`
   As notificações ficam em uma lista em memória (perdidas a cada reinício), o SMTP é configurado no `__init__` e o envio de email é bloqueante dentro do request.

6. **[MEDIUM] Queries N+1**: `routes/task_routes.py:41-57`, `routes/user_routes.py:22`, `routes/report_routes.py:53-68`
   Na listagem de tarefas, por exemplo, `User.query.get` e `Category.query.get` são chamados para cada tarefa do loop.

7. **[MEDIUM] `except:` genérico**: `routes/task_routes.py:62, 137, 204, 236`, `routes/user_routes.py:130, 149`, `routes/report_routes.py:186, 207, 221`
   Qualquer exceção é capturada e descartada, o que esconde a causa real dos erros.

8. **[LOW] Constantes definidas e não usadas**: `utils/helpers.py:110-116` x `routes/task_routes.py:110, 177`, `routes/user_routes.py:64, 71`
   O `helpers.py` define as listas de status e roles, mas as rotas repetem os valores escritos à mão.

9. **[LOW] `print` no lugar de logging**: `routes/task_routes.py:149, 153, 219, 234`, `routes/user_routes.py:83, 89, 147`, `services/notification_service.py:21, 24`

## B) Construção da Skill

A skill fica em `.claude/skills/refactor-arch/` e é a mesma nos 3 projetos (`diff -r` entre as 3 cópias sem diferença):

```text
refactor-arch/
├── SKILL.md                            194 linhas: fluxo das 3 fases, regras de ouro, formato de saída
└── references/
    ├── project-analysis.md             338 linhas: Fase 1 (stack, banco, domínio, endpoints, arquitetura)
    ├── anti-patterns-catalog.md        897 linhas: Fase 2 (28 anti-patterns com sinais e severidade)
    ├── report-template.md              149 linhas: Fase 2 (formato do relatório)
    ├── mvc-guidelines.md               500 linhas: Fase 3 (estrutura alvo e regras entre camadas)
    └── refactoring-playbook.md       2.154 linhas: Fase 3 (23 transformações com código antes/depois)
```

| Área de conhecimento exigida | Arquivo |
|---|---|
| Análise de projeto | `project-analysis.md` |
| Catálogo de anti-patterns | `anti-patterns-catalog.md` |
| Template de relatório | `report-template.md` |
| Guidelines de arquitetura | `mvc-guidelines.md` |
| Playbook de refatoração | `refactoring-playbook.md` |

### Decisões de design

**SKILL.md é o fluxo, as referências são o conhecimento.** O SKILL.md diz o que fazer em cada fase, em que ordem e o que imprimir; não traz sinais de detecção nem código. Cada referência é lida inteira só no início da fase que a usa (tabela "Referências" do SKILL.md). Assim, na Fase 1 o contexto não carrega as ~2.650 linhas de guidelines e playbook que só a Fase 3 usa, e sobra espaço para ler o código do projeto.

**Invocação só por comando.** O frontmatter tem `disable-model-invocation: true`: uma skill que reescreve o projeto inteiro não deve disparar sozinha porque alguém falou em "refatorar". O argumento opcional é o caminho do relatório (`/refactor-arch ../reports/audit-project-1.md`); sem ele, o relatório vai para `<raiz do git>/reports/audit-<pasta>.md`.

**Regras de ouro no topo do SKILL.md**, porque valem para as 3 fases:

- Nenhum arquivo do projeto muda antes do `y`. A única escrita antes da pausa é o relatório, gravado antes da pergunta para a pessoa poder abri-lo e revisá-lo. Depois da pergunta `[y/n]`, a skill encerra o turno.
- Todo finding cita `arquivo:linha` conferido na leitura.
- O contrato externo (rotas, métodos, campos, porta, comando de start) é preservado. As exceções são correções de segurança, que o relatório declara no campo `Contract` (por exemplo, "rota passa a exigir autenticação") e o resumo da Fase 3 lista.
- Não commitar, não apagar dados, não tocar em `.claude/`. O seed só pode ter imports e caminhos ajustados.

**Fase 3 com linha de base.** Antes de mexer no código, a skill sobe a aplicação original, chama os endpoints do inventário da Fase 1 e anota o status de cada um. Depois da refatoração, chama os mesmos endpoints e compara. Endpoints do tipo `destrutiva` (como `/admin/reset-db`) não são chamados, e `DELETE` só roda sobre registros criados pela própria validação. Rota que passou a exigir autenticação é chamada sem credencial (deve dar 401/403) e com a credencial de desenvolvimento (deve dar o status da linha de base). O resumo usa ✓ ou ✗ conforme o que aconteceu, com até 3 rodadas de correção.

**Relatório.** Segue o formato do exemplo do enunciado (banner, `Summary`, findings com `File`, `Description`, `Impact`, `Recommendation`, `Total`), em Markdown que renderiza no GitHub, com alguns campos a mais: `ID` do catálogo, nome da transformação do playbook no fim da recomendação, `Contract` para quebras de contrato intencionais e a seção `Catalog coverage`, que sempre diz contra quais versões as APIs deprecated foram verificadas. Segredos aparecem mascarados (no máximo 4 caracteres), porque o relatório é commitado.

**Projetos grandes.** Até ~4.000 linhas, a Fase 2 lê tudo no contexto principal. Acima disso, divide os arquivos em lotes e delega a leitura a subagentes em paralelo, conferindo depois as linhas dos findings CRITICAL e HIGH. Os 3 projetos do desafio ficaram abaixo do limite, então esse caminho não foi exercitado.

**Playbook com código executado.** São 23 transformações (T01 a T23), uma para cada nome citado no catálogo, cada uma com Resolve, Passos, Antes, Depois, Armadilhas e Confira, em Python (Flask com `sqlite3` e com Flask-SQLAlchemy) e JavaScript (Express 4 com `sqlite3`). Todo código "depois" foi rodado em pasta temporária antes de entrar no arquivo (test client do Flask, Flask-SQLAlchemy com warnings como erro, Express com os `node_modules` do projeto 2). O playbook também define a ordem segura de aplicação (fundação; um domínio por vez; integrações e transações; segurança de acesso; acabamento) e o checklist pós-refatoração.

**Exemplos fora dos 3 projetos.** Os exemplos das referências usam um domínio fictício de clínica (pacientes, médicos, consultas, pagamentos), e não o código dos projetos-alvo. Se as referências trouxessem a resposta pronta de cada projeto, a skill funcionaria nos 3 e em mais nenhum.

### Anti-patterns do catálogo

São 28 entradas, com sinais de detecção concretos (padrões de busca por linguagem) e uma regra de ajuste de severidade quando faz sentido. A coluna "Encontrado" mostra em quais projetos a Fase 2 registrou cada um.

| ID | Anti-pattern | Severidade | Encontrado |
|---|---|---|---|
| SEC-01 | SQL Injection | CRITICAL | P1 |
| SEC-02 | Hardcoded Credentials | CRITICAL | P1, P2, P3 |
| SEC-03 | Missing Authentication / Authorization | CRITICAL | P1, P2, P3 |
| SEC-04 | Sensitive Data Exposure | CRITICAL | P1, P2, P3 |
| SEC-05 | Insecure Password Storage | CRITICAL | P1, P2, P3 |
| SEC-06 | Simulated Critical Decision | CRITICAL | P2 |
| SEC-07 | Insecure Runtime Configuration | MEDIUM | P1, P3 |
| SEC-08 | Command / Code Injection | CRITICAL | |
| ARC-01 | God Class / God Module | CRITICAL | P2 |
| ARC-02 | Business Logic in the Wrong Layer | HIGH | P1, P3 |
| ARC-03 | Global Mutable State | HIGH | P1, P2 |
| ARC-04 | Tight Coupling without Dependency Injection | HIGH | P1, P2, P3 |
| ARC-05 | Callback Hell | HIGH | P2 |
| ARC-06 | Missing Transaction / Referential Integrity | HIGH | P1, P2 |
| ARC-07 | Schema and Seed Coupled to Application Code | MEDIUM | P1, P2, P3 (LOW) |
| ARC-08 | Disorganized Routing / Middleware Misuse | LOW | P1, P2, P3 |
| PRF-01 | N+1 Query | MEDIUM | P1, P2, P3 |
| PRF-02 | Unbounded Query / In-Memory Aggregation | MEDIUM | P1 (LOW), P2, P3 |
| ERR-01 | Decentralized Error Handling | MEDIUM | P1, P2, P3 |
| ERR-02 | Swallowed Exceptions | MEDIUM | P2, P3 |
| QLT-01 | Missing Input Validation | MEDIUM | P1, P2, P3 |
| QLT-02 | Duplicated Code | MEDIUM | P1, P3 |
| QLT-03 | Print / Console as Logging | LOW | P1, P2, P3 |
| QLT-04 | Magic Numbers and Strings | LOW | P1, P2, P3 |
| QLT-05 | Poor Naming | LOW | P1, P2, P3 |
| QLT-06 | Dead Code and Unused Imports | LOW | P1, P2, P3 |
| QLT-07 | Verbose or Inconsistent Code | LOW | P1, P2, P3 |
| DEP-01 | Deprecated API | MEDIUM ou LOW | P3 (2 findings) |

Distribuição: 8 CRITICAL, 5 HIGH, 8 MEDIUM e 6 LOW, mais o DEP-01, que é MEDIUM ou LOW conforme a API.

**Por que estes.** O ponto de partida foi a análise manual (seção A): cada um dos 28 itens dela corresponde a uma entrada do catálogo. As severidades seguem a escala do enunciado: segurança que expõe dados ou permite acesso indevido é CRITICAL; violação de MVC/SOLID que impede testar em isolamento é HIGH; duplicação, performance e validação são MEDIUM; legibilidade é LOW. Algumas entradas não vieram dos 3 projetos, mas de problemas comuns em backends legados, para a skill não depender deles: SEC-08 (injeção de comando, `eval`, desserialização insegura, path traversal) não aparece em nenhum dos 3.

**O catálogo achou o que a análise manual não tinha.** Rodando os sinais nos 3 projetos, apareceram problemas que a leitura manual deixou passar, e que os relatórios registram: no projeto 3, o cadastro e a atualização de usuário aceitam `role` vindo do body (qualquer um vira admin, SEC-03), a senha mínima é de 4 caracteres (SEC-05), as estatísticas carregam todas as tarefas para contar em memória (PRF-02) e `marshmallow` e `requests` estão no `requirements.txt` sem ser importados (QLT-06).

**APIs deprecated (DEP-01).** O catálogo lista 13 APIs Python e 13 Node/Express, cada uma com a versão a partir da qual é deprecated, o sinal de busca, o equivalente moderno e a severidade. Uma API só é deprecated em relação a uma versão, então a Fase 2 confere o manifesto (ou, sem versão declarada, o ambiente local) e escreve no relatório contra quais versões verificou. O catálogo também lista padrões legados que não são finding sozinhos (callbacks do `sqlite3`, `Model.query`), para evitar falso positivo. No projeto 3, a skill reportou `datetime.utcnow()` (deprecated desde o Python 3.12) e `Model.query.get()` (legado no SQLAlchemy 2.x); nos projetos 1 e 2, registrou "none found" com as versões conferidas, o que está correto para Flask 3.1.1 e Express 4.22.1.

### Agnosticismo de tecnologia

- **Detecção pelo manifesto.** A `project-analysis.md` identifica a linguagem por `requirements.txt`/`pyproject.toml`, `package.json` (com TypeScript), `go.mod`, `pom.xml`/`build.gradle`, `composer.json`, `Gemfile` e `.csproj`, e o framework e a versão pelo manifesto ou lockfile. Entry point, comando de start e porta também têm heurísticas por stack.
- **Regra separada do que varia por stack.** As guidelines descrevem uma árvore MVC neutra (config, models, routes, controllers, services, middlewares, composition root) e uma tabela de equivalência para Python, JS/TS, Go, Spring, NestJS, Django, Laravel e Rails, com o princípio "a convenção do framework vence a árvore". As verificações de violação entre camadas (V1 a V8) trazem sinais de busca para Python, JS/TS, Go, Java/Kotlin, PHP e Ruby. Sem isso, a conferência daria "zero ocorrências" falso numa stack sem sinais.
- **Estratégia pela arquitetura encontrada.** A Fase 1 classifica o projeto (monolito, God Class, camadas parciais, camadas completas) e as guidelines dizem o que fazer em cada caso. Em camadas parciais, a skill reaproveita o que existe e trata "pasta com nome certo e responsabilidade errada" como problema.
- **Stack sem exemplo.** O SKILL.md manda aplicar o princípio da transformação com os idiomas da linguagem e declarar isso no resumo.
- **Prova prática.** A pasta da skill foi copiada sem nenhuma alteração do projeto 1 para o 2 e funcionou de primeira em Express. A única mudança feita depois (ver desafio 3 abaixo) foi de fluxo, não de stack.

### Desafios encontrados e como resolvi

1. **O Git Bash quebrou o comando.** Na primeira execução do projeto 2, rodada pelo Git Bash, o MSYS converteu `/refactor-arch` num caminho do Windows. A skill não foi invocada como comando: o modelo seguiu o SKILL.md por conta própria e não imprimiu o bloco PHASE 1. Solução: rodar pelo PowerShell (ou `MSYS_NO_PATHCONV=1` no Git Bash). A tentativa foi descartada e refeita.
2. **Escrita em `../reports/` negada.** A sessão aberta na pasta do projeto não tinha permissão para gravar fora dela. Solução: `--add-dir ../reports` no comando.
3. **Resumo da Fase 1 só no raciocínio.** Na primeira execução do projeto 3, o relatório saiu correto, mas o bloco PHASE 1 não foi impresso: o SKILL.md dizia "imprima e siga direto para a Fase 2" sem dizer em que mensagem, e o modelo montou o resumo só no raciocínio. Em execução não interativa, só a última mensagem aparece. Solução no SKILL.md: o resumo é texto visível, escrito antes de abrir as referências da Fase 2 e repetido no topo da mensagem final da Fase 2. Refeita, a execução imprimiu o bloco.
4. **Validação que apagaria o banco.** Uma primeira versão mandava a validação chamar "todos os endpoints", o que incluiria `/admin/reset-db` no projeto 1. Solução: o inventário da Fase 1 classifica cada rota (leitura, criação, alteração, destrutiva); as destrutivas não são chamadas e o `DELETE` só roda sobre registros criados pela validação. Nas execuções, o projeto 1 validou numa cópia do `loja.db` e o projeto 3 restaurou o `instance/tasks.db` a partir de um backup (terminou idêntico).
5. **Seed versus regra de não mexer em dados.** A regra "seed intacto" impedia o projeto 3, cujo `seed.py` importa `models.*`, que a Fase 3 move. Solução: o seed pode ter imports e caminhos ajustados, mas não muda o que insere ou apaga. Efeito colateral: as senhas do seed do projeto 3 continuam literais (`1234`).
6. **Tamanho das referências.** O playbook tem ~2.150 linhas, porque o código "depois" está completo nas duas linguagens. A Fase 3 lê ~2.650 linhas de referência. Havia um plano de corte (o segundo exemplo de linguagem nas transformações LOW), mas não foi preciso: as 3 execuções completaram a Fase 3 com as referências inteiras.
7. **Variação entre execuções.** As duas execuções do projeto 3 deram relatórios quase iguais, mas a primeira classificou a exclusão em cascata manual (ARC-06) como HIGH e a segunda a descartou em "Checked, no occurrence" (a remoção acontece num único commit). Isso mostra que a fronteira de alguns anti-patterns depende de julgamento.
8. **Quebras de contrato fora do relatório e relatório editado.** No projeto 1, a Fase 3 fez mudanças de comportamento que o relatório não previa (host `127.0.0.1`, 404 em JSON, 409 ao apagar produto com pedidos, senha mínima 8) e as listou no resumo. No projeto 3, ela acrescentou um `Contract` ao relatório já aprovado. No projeto 3, também não atualizou o README do projeto. Depois das 3 execuções, entraram 2 regras no SKILL.md: o relatório aprovado não muda na Fase 3 (desvios vão só no resumo) e a Fase 3 atualiza o README do projeto quando a forma de subir ou chamar a API muda. **Essas 2 regras não foram testadas: entraram depois das execuções, e os resultados abaixo são da versão anterior.**

## C) Resultados

### Resumo dos relatórios

| Projeto | Stack detectada | CRITICAL | HIGH | MEDIUM | LOW | Total | APIs deprecated |
|---|---|:-:|:-:|:-:|:-:|:-:|---|
| [code-smells-project](reports/audit-project-1.md) | Python + Flask 3.1.1 (sqlite3) | 5 | 4 | 6 | 7 | 22 | nenhuma (correto para Flask 3.1.1) |
| [ecommerce-api-legacy](reports/audit-project-2.md) | Node.js + Express 4.22.1 (sqlite3) | 6 | 4 | 6 | 6 | 22 | nenhuma (correto para Express 4.22.1) |
| [task-manager-api](reports/audit-project-3.md) | Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 | 4 | 2 | 9 | 7 | 22 | `datetime.utcnow()`, `Model.query.get()` |

Todos os problemas da análise manual (seção A) aparecem nos relatórios: 10 de 10 no projeto 1, 9 de 9 no 2 e 9 de 9 no 3. Todo finding tem `arquivo:linha`, e os findings estão ordenados de CRITICAL para LOW.

Custo e duração das execuções aceitas (Claude Code em modo não interativo, dados do log de cada sessão):

| Projeto | Fases 1 e 2 | Fase 3 | Tentativas |
|---|---|---|---|
| code-smells-project | 18 turnos, ~4,5 min, US$ 1,66 | 67 turnos, ~8 min, US$ 5,60 | 1 |
| ecommerce-api-legacy | 16 turnos, ~3 min, US$ 1,26 | 48 turnos, ~5,5 min, US$ 3,43 | 2 (desafios 1 e 2) |
| task-manager-api | 22 turnos, ~4,3 min, US$ 1,64 | 74 turnos, ~8 min, US$ 5,50 | 2 (desafio 3) |

### Antes e depois

#### Projeto 1: code-smells-project (monolito de 4 arquivos → MVC em `src/`)

```text
ANTES (~780 linhas)          DEPOIS (~1.190 linhas em src/)
app.py                       app.py                      entry point fino (python app.py, porta 5000)
controllers.py               .env.example
models.py                    src/
database.py                  ├── app.py                  composition root (create_app)
requirements.txt             ├── config/settings.py
                             ├── database.py             conexão por request, schema, seed, transação
                             ├── errors.py, validators.py
                             ├── models/                 produto, usuario, pedido
                             ├── services/               admin, pedido, produto, token, notifier (+ dev)
                             ├── controllers/            admin, pedido, produto, relatorio, sistema, usuario
                             ├── routes/                 um Blueprint por domínio (mesmos caminhos)
                             └── middlewares/            auth.py, error_handler.py
```

#### Projeto 2: ecommerce-api-legacy (God Class → MVC)

```text
ANTES (~180 linhas)          DEPOIS (~635 linhas, 27 arquivos)
src/app.js                   src/app.js                  composition root e entry point (npm start, porta 3000)
src/AppManager.js            src/config/                 index.js (ambiente), logger.js
src/utils.js                 src/database.js             wrapper em Promises, transação, schema, seed
api.http                     src/errors.js, src/validators.js
package.json                 src/models/                 user, course, enrollment, payment, auditLog
                             src/services/               checkout, report, payment.gateway (+ fake)
                             src/controllers/            checkout, admin, user
                             src/routes/                 checkout, admin, user (express.Router)
                             src/middlewares/            auth, errorHandler, asyncHandler, sendError
                             src/utils/                  password (scrypt), mask (cartão)
                             .env.example, api.http (com token)
```

#### Projeto 3: task-manager-api (camadas parciais → MVC completo)

```text
ANTES (~1.158 linhas)        DEPOIS (~1.204 linhas, 36 arquivos)
app.py                       app.py                      entry point fino (9 linhas, porta 5000)
database.py                  seed.py                     só imports e utc_now() trocados
seed.py                      .env.example
models/                      src/
  user, task, category       ├── app.py                  composition root (create_app)
routes/                      ├── config/settings.py
  task, user, report         ├── database.py, errors.py, validators.py
services/                    ├── models/                 base, user, task, category
  notification_service       ├── services/               task, report, notification, notifier (+ dev), token
utils/                       ├── controllers/            task, user, category, report, health (camada nova)
  helpers                    ├── routes/                 task, user, category (saiu de report), report, health
                             ├── middlewares/            auth.py, error_handler.py
                             └── utils/clock.py          utc_now()
```

No projeto 3, as pastas existentes foram reaproveitadas e movidas para `src/`. A camada que faltava (controllers) foi criada, a lógica saiu das rotas, o `helpers.py` sem uso foi removido e `marshmallow` e `requests` saíram do `requirements.txt`.

### Checklist de validação

O ✓ em "Endpoints originais respondem corretamente" vale com as quebras de contrato de segurança declaradas (rotas que passaram a exigir token, senha fora das respostas).

| Item | P1 code-smells | P2 ecommerce-legacy | P3 task-manager |
|---|:-:|:-:|:-:|
| **Fase 1: Análise** | | | |
| Linguagem detectada corretamente | ✓ Python | ✓ JavaScript (Node.js) | ✓ Python |
| Framework detectado corretamente | ✓ Flask 3.1.1 | ✓ Express 4.22.1 | ✓ Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 |
| Domínio da aplicação descrito corretamente | ✓ e-commerce | ✓ LMS com checkout | ✓ gerenciador de tarefas |
| Número de arquivos condiz com a realidade | ✓ 4 | ✓ 3 | ✓ 15 (3 `__init__.py` vazios) |
| **Fase 2: Auditoria** | | | |
| Relatório segue o template | ✓ | ✓ | ✓ |
| Cada finding tem arquivo e linhas exatos | ✓ | ✓ | ✓ |
| Findings ordenados por severidade | ✓ | ✓ | ✓ |
| Mínimo de 5 findings | ✓ 22 | ✓ 22 | ✓ 22 |
| Detecção de APIs deprecated incluída | ✓ nenhuma, versões conferidas | ✓ nenhuma, versões conferidas | ✓ 2 findings |
| Pausa e pede confirmação antes da Fase 3 | ✓ | ✓ | ✓ |
| **Fase 3: Refatoração** | | | |
| Estrutura de diretórios segue padrão MVC | ✓ | ✓ | ✓ |
| Configuração extraída para módulo de config | ✓ `src/config/settings.py` | ✓ `src/config/index.js` | ✓ `src/config/settings.py` |
| Models criados para abstrair dados | ✓ | ✓ | ✓ |
| Views/Routes separadas | ✓ Blueprints | ✓ Routers | ✓ Blueprints |
| Controllers concentram o fluxo | ✓ | ✓ | ✓ |
| Error handling centralizado | ✓ | ✓ | ✓ |
| Entry point claro | ✓ `app.py` | ✓ `src/app.js` | ✓ `app.py` |
| Aplicação inicia sem erros | ✓ | ✓ | ✓ |
| Endpoints originais respondem corretamente | ✓ 17/17 | ✓ 8/8 | ✓ 38/38 |

Os números da última linha são da validação feita pela própria skill (chamadas da linha de base repetidas no código novo). No projeto 1, os 2 endpoints destrutivos não foram executados. Nos 3 projetos, a revarredura da skill terminou com zero findings CRITICAL ou HIGH.

### Logs das aplicações rodando após a refatoração

Além da validação da skill, cada projeto refatorado foi conferido com uma suíte de integração caixa-preta (pytest + requests, só HTTP). A suíte foi escrita antes da skill, contra os projetos originais, e é uma ferramenta local de controle, fora do entregável. Ela tem testes de contrato (status e campos essenciais) e testes de "mudança esperada", que comprovam as vulnerabilidades: falham no original e devem passar depois da refatoração.

| Projeto | Original: contrato / mudança esperada | Refatorado |
|---|---|---|
| code-smells-project | 40 passam / 6 falham | **46/46** |
| ecommerce-api-legacy | 13 passam / 1 falha | **15/15** |
| task-manager-api | 65 passam / 4 falham | **73/73** |

A suíte foi adaptada depois de cada refatoração: o cliente de teste envia o token de admin (definido por variável de ambiente), e entraram testes novos de mudança esperada para as rotas que passaram a exigir autenticação. Sem as variáveis, a suíte se comporta como antes contra o original.

**Projeto 1** (`ADMIN_TOKEN=dev-admin-token python app.py`):

```text
2026-12-02 08:45:54,036 WARNING src.config.settings: SECRET_KEY ausente: usando chave aleatória deste processo (tokens expiram ao reiniciar)
2026-12-02 08:45:54,037 WARNING src.services.notifier_dev: Notificador de desenvolvimento ativo: email, SMS e push só são registrados no log
2026-12-02 08:45:54,041 INFO __main__: Servidor iniciado em http://127.0.0.1:5000
 * Serving Flask app 'src.app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
2026-12-02 08:45:54,940 INFO werkzeug: 127.0.0.1 - - [02/Dec/2026 08:45:54] "GET /health HTTP/1.1" 200 -
2026-12-02 08:45:54,994 INFO src.controllers.produto_controller: Produto criado com ID: 52
2026-12-02 08:45:54,995 INFO werkzeug: 127.0.0.1 - - [02/Dec/2026 08:45:54] "POST /produtos HTTP/1.1" 201 -
2026-12-02 08:45:55,003 INFO src.controllers.produto_controller: Listando 15 produtos
2026-12-02 08:45:55,004 INFO werkzeug: 127.0.0.1 - - [02/Dec/2026 08:45:55] "GET /produtos HTTP/1.1" 200 -
2026-12-02 08:45:55,085 INFO werkzeug: 127.0.0.1 - - [02/Dec/2026 08:45:55] "GET /produtos/999999999 HTTP/1.1" 404 -
2026-12-02 08:45:55,088 INFO werkzeug: 127.0.0.1 - - [02/Dec/2026 08:45:55] "POST /produtos HTTP/1.1" 400 -
...
test_project1.py::TestMudancasEsperadas::test_login_resiste_a_sql_injection PASSED
test_project1.py::TestMudancasEsperadas::test_admin_query_exige_autenticacao PASSED
test_project1.py::TestMudancasEsperadas::test_admin_reset_db_exige_autenticacao PASSED
============================= 46 passed in 4.45s ==============================
```

**Projeto 2** (`ADMIN_TOKEN=dev-admin-token npm start`):

```text
> node src/app.js

2026-12-05T13:15:14.560Z WARN SEED_PASSWORD ausente: usuário do seed criado com senha aleatória
2026-12-05T13:15:14.604Z WARN PAYMENT_GATEWAY_KEY ausente: gateway de pagamento FAKE ativo, nenhuma cobrança é real
2026-12-05T13:15:14.608Z INFO Frankenstein LMS rodando na porta 3000...
2026-12-05T13:15:17.660Z INFO Cobrança do curso 2 no cartão ****4444: aprovada
2026-12-05T13:15:17.747Z INFO Cobrança do curso 2 no cartão ****4444: recusada
...
test_project2.py::TestUsuarios::test_deletar_usuario PASSED
test_project2.py::TestMudancasEsperadas::test_relatorio_financeiro_exige_autenticacao PASSED
test_project2.py::TestMudancasEsperadas::test_deletar_usuario_exige_autenticacao PASSED
============================= 15 passed in 0.39s ==============================
```

O cartão aparece mascarado (`****4444`) e a chave do gateway não aparece mais no log, como pedia o finding SEC-04.

**Projeto 3** (`python seed.py && python -W default app.py`, numa cópia do banco):

```text
SECRET_KEY ausente: usando chave aleatória deste processo (tokens expiram ao reiniciar)
2026-12-05 15:10:05,967 WARNING src.services.notifier_dev: SMTP_URL ausente: notificador de desenvolvimento ativo, nenhum email é enviado
 * Serving Flask app 'src.app'
 * Debug mode: off
 * Running on http://127.0.0.1:5000
2026-12-05 15:10:06,148 INFO werkzeug: 127.0.0.1 - - [05/Dec/2026 15:10:06] "GET /health HTTP/1.1" 200 -
2026-12-05 15:10:09,779 INFO werkzeug: 127.0.0.1 - - [05/Dec/2026 15:10:09] "POST /login HTTP/1.1" 200 -
2026-12-05 15:10:09,875 INFO src.controllers.user_controller: Usuário criado: 4
2026-12-05 15:10:09,875 INFO werkzeug: 127.0.0.1 - - [05/Dec/2026 15:10:09] "POST /users HTTP/1.1" 201 -
2026-12-05 15:10:10,005 INFO werkzeug: 127.0.0.1 - - [05/Dec/2026 15:10:10] "POST /users HTTP/1.1" 409 -
...
test_project3.py::TestMudancasEsperadas::test_login_nao_retorna_senha PASSED
test_project3.py::TestMudancasEsperadas::test_relatorio_geral_exige_autenticacao PASSED
test_project3.py::TestMudancasEsperadas::test_token_forjado_nao_autoriza PASSED
============================= 73 passed in 5.70s ==============================
```

Com `-W default`, o boot não mostrou nenhum aviso de deprecation: as duas APIs do DEP-01 foram substituídas.

### Comportamento da skill em stacks diferentes

**Projeto 1 (Python/Flask, monolito).** Foi o caso de maior reestruturação: 4 arquivos viraram camadas em `src/` e os 3 arquivos antigos foram removidos, com um `app.py` fino no lugar do original. Passou na primeira execução. A skill fez mais do que o relatório pedia em alguns pontos e declarou tudo no resumo: host padrão `127.0.0.1`, erros sempre em JSON (inclusive o 404, que era HTML), 409 ao apagar produto com pedidos, senha mínima de 8 caracteres e `token` no login. Em vez de invalidar as senhas antigas em texto puro, como dizia o relatório, ela as migra para hash no primeiro login correto.

**Projeto 2 (Node.js/Express, God Class).** A mesma skill, sem nenhuma alteração, detectou Express pela versão do lockfile e aplicou as transformações próprias de JavaScript: callbacks do `sqlite3` viraram Promises com async/await, o checkout ficou numa transação (com fila, porque a conexão é única) e as FKs ganharam `ON DELETE CASCADE`. A aprovação de pagamento pelo prefixo do cartão foi para trás de uma interface `PaymentGateway`, com uma implementação fake explícita, escolhida quando falta `PAYMENT_GATEWAY_KEY` e recusada no boot com `APP_ENV=production`. Ela preservou o formato de erro do original (texto puro, não JSON), como manda a regra do contrato. Diferença em relação ao projeto 1: manteve o host em todas as interfaces, porque o relatório não tinha um finding SEC-07 que previsse essa quebra.

**Projeto 3 (Python/Flask, camadas parciais).** A Fase 1 classificou o projeto como "camadas parciais" e notou que `services/` e `utils/` não eram usados por ninguém. A Fase 2 encontrou problemas apesar das pastas (lógica nas rotas, `role` aceito do cliente, token falso `fake-jwt-token-<id>`) e reportou as 2 APIs deprecated. A Fase 3 reaproveitou models e services, criou a camada de controllers e trocou o token falso por um token assinado com `itsdangerous`, que já vem com o Flask. Na validação, a skill comparou o corpo JSON de 13 leituras com o original: todos iguais, salvo a remoção do `password`. Pontos a notar: o `README.md` do projeto não foi atualizado (as instruções certas estão na seção D abaixo), `POST /users` passou a exigir admin (um banco vazio precisa do `seed.py` para ter o primeiro admin) e as senhas do seed continuam `1234`, porque a skill não pode mudar o que o seed insere.

**Em comum.** Nos 3 projetos, a skill parou na pergunta `[y/n]` sem alterar nada, manteve comando de start e porta, não commitou e terminou com zero findings CRITICAL/HIGH na revarredura. Nos 3, ela também avisou que os segredos antigos continuam no histórico do git e devem ser trocados. Em projetos menores ou mais simples, o resultado tem mais linhas que o original (P2: ~180 → ~635), porque cada camada, validação e tratamento de erro passa a existir de forma explícita.

## D) Como Executar

### Pré-requisitos

- [Claude Code](https://docs.anthropic.com/en/docs/claude-code/overview) instalado e autenticado (`claude --version`).
- Python 3 com `pip` (as execuções usaram 3.13.7) para os projetos 1 e 3.
- Node.js com `npm` (as execuções usaram 22.14.0) para o projeto 2.
- Git.

No Windows, rode os comandos pelo **PowerShell**. No Git Bash, o `/refactor-arch` vira um caminho do Windows antes de chegar ao Claude Code; se for usar o Git Bash, defina `MSYS_NO_PATHCONV=1` antes.

### Executar a skill

Os 3 projetos deste repositório já estão refatorados. Para repetir a execução sobre o código original, crie uma cópia de trabalho no commit inicial e copie a skill para os 3 projetos:

```bash
git worktree add ../refactor-original 6d1ce62
for p in code-smells-project ecommerce-api-legacy task-manager-api; do
  mkdir -p ../refactor-original/$p/.claude/skills
  cp -r code-smells-project/.claude/skills/refactor-arch ../refactor-original/$p/.claude/skills/
done
mkdir ../refactor-original/reports
cd ../refactor-original
```

**Modo interativo**, um projeto de cada vez:

```bash
cd code-smells-project
claude --add-dir ../reports
> /refactor-arch ../reports/audit-project-1.md
#   Fase 1 imprime o resumo, Fase 2 grava o relatório e pergunta:
#   Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
> y
```

Repita em `ecommerce-api-legacy` (`../reports/audit-project-2.md`) e em `task-manager-api` (`../reports/audit-project-3.md`). O `--add-dir ../reports` permite gravar o relatório fora da pasta do projeto.

**Modo não interativo** (como foram feitas as execuções documentadas), em PowerShell:

```powershell
cd code-smells-project
$id = [guid]::NewGuid().ToString()
claude -p "/refactor-arch ../reports/audit-project-1.md" --session-id $id --add-dir ../reports --permission-mode acceptEdits --allowedTools Bash
# revise ../reports/audit-project-1.md e, se aprovar:
claude -p "y" --resume $id --add-dir ../reports --permission-mode acceptEdits --allowedTools Bash
```

A primeira chamada para na pergunta `[y/n]`, e o relatório pode ser revisado antes de responder. A Fase 3 não commita: revise com `git status` e `git diff` e commite você mesmo.

### Validar a refatoração

O resumo da Fase 3 já traz a validação da skill (boot, endpoints comparados com a linha de base, checklist MVC). Para conferir à mão, suba cada projeto e chame alguns endpoints. Os projetos 1 e 3 usam a porta 5000: suba um de cada vez.

**Projeto 1: code-smells-project** (porta 5000)

```bash
cd code-smells-project
pip install -r requirements.txt
ADMIN_TOKEN=dev-admin-token python app.py        # PowerShell: $env:ADMIN_TOKEN="dev-admin-token"; python app.py

curl http://127.0.0.1:5000/health                # 200, sem secret_key nem db_path
curl http://127.0.0.1:5000/produtos              # 200, lista de produtos
curl -i http://127.0.0.1:5000/usuarios           # 401 sem token
curl -H "Authorization: Bearer dev-admin-token" http://127.0.0.1:5000/usuarios   # 200, sem o campo senha
```

**Projeto 2: ecommerce-api-legacy** (porta 3000)

```bash
cd ecommerce-api-legacy
npm install
ADMIN_TOKEN=dev-admin-token npm start

curl -X POST http://127.0.0.1:3000/api/checkout -H "Content-Type: application/json" \
  -d '{"usr":"Ana","eml":"ana@teste.com","pwd":"senhaforte","c_id":2,"card":"4111222233334444"}'   # 200, aprovado
curl -i http://127.0.0.1:3000/api/admin/financial-report                                        # 401 sem token
curl -H "Authorization: Bearer dev-admin-token" http://127.0.0.1:3000/api/admin/financial-report # 200
```

O `api.http` do projeto tem as mesmas chamadas para a extensão REST Client do VS Code.

**Projeto 3: task-manager-api** (porta 5000)

O `README.md` deste projeto ainda traz as instruções do original (veja a seção C). Use estas:

```bash
cd task-manager-api
pip install -r requirements.txt
python seed.py        # apaga e recria os dados de exemplo; cria o admin joao@email.com / 1234
python app.py         # http://127.0.0.1:5000

curl http://127.0.0.1:5000/tasks                 # 200
curl -i http://127.0.0.1:5000/users              # 401 sem token
curl -X POST http://127.0.0.1:5000/login -H "Content-Type: application/json" \
  -d '{"email":"joao@email.com","password":"1234"}'                       # 200, devolve token, sem password
curl -H "Authorization: Bearer <token do login>" http://127.0.0.1:5000/users   # 200
```

Variáveis opcionais de cada projeto (`SECRET_KEY`, `HOST`, `APP_DEBUG`, gateway de pagamento, SMTP) estão no `.env.example` de cada um.

**O que conta como sucesso:** a aplicação sobe sem erro com o mesmo comando e a mesma porta do original, os endpoints de leitura e criação respondem com os mesmos status de antes e as rotas administrativas recusam chamadas sem token (401) e aceitam com o token de desenvolvimento. As quebras de contrato intencionais de cada projeto estão no campo `Contract` dos relatórios em `reports/`.
