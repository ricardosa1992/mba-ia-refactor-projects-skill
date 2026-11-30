# Template do relatório de auditoria (Fase 2)

O relatório é o que a pessoa lê para decidir se libera a Fase 3, e é o mapa que a Fase 3 segue para corrigir. Por isso o formato é fixo: o mesmo cabeçalho, a mesma ordem e os mesmos campos em todo projeto, para que dois relatórios possam ser comparados lado a lado e para que nenhum finding chegue à Fase 3 sem arquivo, linha e correção.

O conteúdo impresso no fim da Fase 2 e o conteúdo gravado no arquivo do relatório são **idênticos**. A única coisa que fica fora do arquivo é a pergunta de confirmação (`Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]`), que pertence à conversa, não ao relatório.

## 1. Formato

Copie a estrutura abaixo e troque o que está entre `<>`. Rótulos, títulos de seção e a ordem das seções não mudam e não se traduzem; os textos dos campos são escritos no idioma da conversa.

````markdown
```text
================================
ARCHITECTURE AUDIT REPORT
================================
Project: <nome da pasta do projeto>
Stack:   <linguagem> + <framework e versão>, <acesso ao banco>
Files:   <N> analyzed | ~<L> lines of code
```

## Summary
CRITICAL: <n> | HIGH: <n> | MEDIUM: <n> | LOW: <n>

## Findings

### [CRITICAL] <título do finding>
- **ID:** <ID do catálogo>
- **File:** `<arquivo>:<linhas>`; `<arquivo>:<linhas>`
- **Description:** <o que o código faz de errado, com a evidência>
- **Impact:** <o que acontece por causa disso>
- **Recommendation:** <a correção> (Playbook: <nome da transformação>)

### [HIGH] <título do finding>
- ...

## Catalog coverage
- **Deprecated APIs:** <resultado do DEP-01 e versões usadas como referência>
- **Checked, no occurrence:** <IDs do catálogo sem ocorrência>

```text
================================
Total: <N> findings
================================
```
````

**Por que blocos `text` no cabeçalho e no rodapé.** O relatório é um arquivo `.md`, e o terminal do agente também renderiza Markdown. Fora de um bloco de código, uma linha de `=` logo abaixo de um texto vira título (`ARCHITECTURE AUDIT REPORT` sairia como cabeçalho gigante e as linhas `Project`, `Stack` e `Files` se juntariam num parágrafo só). Dentro do bloco `text`, as molduras aparecem como estão. Pelo mesmo motivo os campos de cada finding são itens de lista: linhas soltas uma embaixo da outra seriam juntadas num parágrafo.

## 2. Cabeçalho

| Campo | Regra |
|---|---|
| Project | nome da pasta do projeto (o diretório atual), não o nome do pacote |
| Stack | linguagem e framework com versão, da ficha da Fase 1, mais como o código chega ao banco: `Python + Flask 3.1.1, sem ORM: SQL cru via sqlite3`; `JavaScript (Node.js) + Express 4.x (^4.18.2), sem ORM: SQL cru via sqlite3`; `Python + Flask 3.0.0 + Flask-SQLAlchemy 3.1.1 (SQLAlchemy 2.x)` |
| Files | os mesmos números do `Source files` da Fase 1. Arquivos vazios ou de teste entram como lá: `15 analyzed (3 empty __init__.py) \| ~1158 lines of code` |

Se os números do cabeçalho divergirem da Fase 1, um dos dois está errado: recontar antes de gravar.

## 3. Summary

- Uma linha, sempre com as quatro severidades na ordem `CRITICAL | HIGH | MEDIUM | LOW`, inclusive as que têm zero (`LOW: 0`).
- Cada número é a contagem de títulos `### [<severidade>]` da seção Findings. A soma das quatro é o `Total` do rodapé.

## 4. Findings

### Ordem

1. Por severidade: todos os CRITICAL, depois HIGH, depois MEDIUM, depois LOW. Nunca intercale.
2. Dentro da mesma severidade, pela ordem do índice do catálogo: `SEC`, `ARC`, `PRF`, `ERR`, `QLT`, `DEP`, e pelo número dentro de cada grupo (`SEC-01` antes de `SEC-02`). Findings fora do catálogo vão por último na sua severidade.
3. Vários findings DEP-01 na mesma severidade seguem a ordem em que aparecem na lista do catálogo.

A ordem fixa dentro da severidade não é estética: ela permite comparar o relatório de duas execuções no mesmo projeto e ver o que mudou.

### Título

`### [<SEVERIDADE>] <nome do anti-pattern>`, com a severidade em maiúsculas entre colchetes e o nome do catálogo, em inglês como lá. Acrescente um complemento curto entre parênteses quando ajudar a distinguir (`Hardcoded Credentials (SECRET_KEY, SMTP)`). Para API deprecated, o título é `Deprecated API: <api>` (`Deprecated API: datetime.utcnow()`).

### Campos

Todos obrigatórios, nesta ordem. Os dois últimos da tabela são opcionais e entram só quando se aplicam, depois de `Recommendation`.

| Campo | O que escrever |
|---|---|
| **ID** | o ID do catálogo (`SEC-01`). Problema real fora do catálogo: `fora do catálogo`, e a justificativa da severidade pela escala do catálogo vai em `Severity note` |
| **File** | todas as ocorrências, no formato da seção 5 |
| **Description** | o que o código faz, com a evidência concreta: nome da função, da variável ou da rota, e um trecho curto quando ele diz mais que a explicação. Para God Class (ARC-01), liste cada responsabilidade com o seu `arquivo:linha`. Para DEP-01, a versão em que a API mudou e a versão do projeto |
| **Impact** | a consequência concreta, não a categoria: "um `' OR '1'='1` no campo email entra sem senha" em vez de "risco de segurança"; "pedido gravado sem itens se o segundo insert falhar" em vez de "inconsistência" |
| **Recommendation** | a correção aplicável a este código, terminando com `(Playbook: <nome da transformação>)`, usando o nome da linha "Playbook" da entrada do catálogo. Para DEP-01, o equivalente moderno da lista e o cuidado de compatibilidade |
| **Contract** (opcional) | a quebra intencional do contrato externo que a correção vai causar: rota que passa a responder 401/403, campo que some da resposta, senhas antigas invalidadas pela troca do hash. A Fase 3 repete essas quebras no resumo |
| **Severity note** (opcional) | quando a severidade difere da padrão da entrada: qual regra de "Ajuste" do catálogo foi aplicada. Para finding fora do catálogo: por que a severidade escolhida, pela escala |

### Exemplo de finding completo

```markdown
### [CRITICAL] SQL Injection
- **ID:** SEC-01
- **File:** `models.py:28, 47-50, 109-111`; `controllers.py:140`
- **Description:** As queries de produtos, usuários e pedidos são montadas por concatenação com valores do request, por exemplo `"SELECT * FROM usuarios WHERE email = '" + email + "'"` em `models.py:110`, usada no login.
- **Impact:** O valor `' OR '1'='1` no campo email faz o login passar sem senha; qualquer rota com parâmetro de texto permite ler ou apagar tabelas.
- **Recommendation:** Trocar toda concatenação por placeholders `?` com os valores numa tupla separada, inclusive nas rotas que recebem inteiros, para que nenhuma query monte valores por string. (Playbook: queries parametrizadas)
```

As linhas acima ilustram a forma; num relatório real, cada número vem da leitura do arquivo.

## 5. Arquivo e linhas

O checklist de aceite exige "arquivo e linhas exatos" em todo finding. Na prática:

- **Caminho** relativo à raiz do projeto, com `/` (`routes/task_routes.py`), mesmo no Windows.
- **Linha** única (`app.py:8`) ou intervalo com hífen simples (`models.py:47-50`). O intervalo cobre o trecho problemático, não a função inteira, exceto quando o problema é a função ou a classe inteira (ARC-01: `AppManager.js:4-139`).
- **Várias ocorrências no mesmo arquivo:** separadas por vírgula, em ordem crescente: `models.py:28, 47-50, 109-111`.
- **Vários arquivos:** cada arquivo no seu código entre crases, separados por `;`, na ordem em que aparecem no mapa da arquitetura.
- **Todas as ocorrências**, sem "etc.", "entre outras" ou "e demais funções". Se a lista é longa (uma API deprecated usada em 30 linhas), ela é longa: a Fase 3 usa essa lista para não deixar nenhuma para trás.
- **Ausências** (não há error handler, nenhuma rota exige autenticação) citam onde a falta se manifesta: as rotas desprotegidas, os `try/except` repetidos, o ponto do entry point onde o handler deveria ser registrado.
- **Manifestos e configuração** também são arquivo e linha: `requirements.txt:4` para uma dependência declarada e não usada.
- Toda linha citada foi conferida na leitura do arquivo, nunca estimada. Linha errada é pior que linha nenhuma: a pessoa abre o arquivo, não encontra o problema e passa a duvidar do resto.

## 6. O que nunca vai no relatório

- **Valor de segredo.** Cite o nome e a linha e mascare o valor, mostrando no máximo os 4 primeiros caracteres: `SECRET_KEY = 'minh****'`, `gatewayKey: 'pk_l****'`. O relatório é commitado e circula; não precisa espalhar a credencial que ele mesmo denuncia.
- **Dado de cartão ou senha** de usuário, mesmo de seed.
- **Achado não confirmado.** Um sinal de busca sem a leitura do critério "Confirme" do catálogo não é finding. Suspeitas que não se confirmaram simplesmente não entram.
- **Travessão ou meia-risca.** Use `:`, `,` ou parênteses.

## 7. Catalog coverage

A seção prova que o catálogo inteiro foi verificado, e não só os IDs que deram resultado ("não verificado" não é uma resposta, ver o catálogo).

- **Deprecated APIs:** sempre presente, porque o checklist de aceite cobra a detecção de APIs deprecated. Com findings: `2 findings (DEP-01), checked against Python 3.13.7 (local), Flask 3.0.0, SQLAlchemy 2.x`. Sem findings: `none found, checked against Node.js 22.14.0 (local), Express 4.21.2 (lockfile)`. As versões são as da Fase 1; quando a versão da linguagem não é declarada, diga que a referência é a local.
- **Checked, no occurrence:** os IDs do catálogo que foram verificados e não renderam finding, em ordem do índice (`SEC-06, SEC-08, ARC-05, ...`). Os IDs com finding não se repetem aqui.

## 8. Poucos findings ou código limpo

O SKILL.md manda refazer a varredura item a item quando sobram menos de 5 findings. Se mesmo assim o número continuar baixo, o relatório sai com o que existe, sem inventar nem inflar severidade: o Summary mostra a contagem real e a seção Catalog coverage mostra que o resto foi verificado. Com zero findings, a seção Findings traz uma linha só: `Nenhum anti-pattern do catálogo encontrado.`

## 9. Conferência antes de gravar

Confira cada item. Eles são o checklist "Fase 2: Auditoria" do desafio, mais o que a Fase 3 precisa para trabalhar:

- [ ] Cabeçalho com `Project`, `Stack` e `Files`, e os números de `Files` iguais aos da Fase 1.
- [ ] Summary com as quatro severidades, cada uma batendo com a contagem de títulos, e a soma igual ao `Total`.
- [ ] Findings em ordem CRITICAL → HIGH → MEDIUM → LOW, e na ordem do catálogo dentro de cada severidade.
- [ ] Todo finding com `ID`, `File`, `Description`, `Impact` e `Recommendation`, e `File` com arquivo e linha conferidos em todas as ocorrências.
- [ ] Toda `Recommendation` termina com `(Playbook: ...)`.
- [ ] Toda severidade diferente da padrão do catálogo tem `Severity note`; toda quebra de contrato prevista tem `Contract`.
- [ ] Mínimo de 5 findings, ou a varredura foi refeita item a item e o número baixo é real (seção 8).
- [ ] `Catalog coverage` com a linha `Deprecated APIs` e as versões de referência.
- [ ] Nenhum segredo por extenso e nenhum travessão ou meia-risca.
- [ ] Arquivo gravado (sobrescrevendo o de uma execução anterior) com o mesmo conteúdo que vai ser impresso, e a pergunta `[y/n]` só na conversa, depois do relatório.
