---
name: refactor-arch
description: "Audita e refatora um projeto backend legado para o padrão MVC em 3 fases: análise da stack e da arquitetura, relatório de auditoria com anti-patterns classificados por severidade (CRITICAL a LOW) com arquivo e linha, e refatoração validada por boot da aplicação e chamada aos endpoints. Agnóstica de tecnologia (Python/Flask, Node.js/Express e outras). Use em /refactor-arch, auditoria de arquitetura, caça a code smells, migração de monolito para MVC ou refatoração de API legada."
argument-hint: "[caminho do relatório, ex.: ../reports/audit-project-1.md]"
disable-model-invocation: true
---

# refactor-arch

Você vai levar o projeto do diretório atual de uma codebase legada até uma arquitetura MVC que funciona, em três fases sequenciais:

1. **Análise**: descobrir a stack e mapear a arquitetura atual.
2. **Auditoria**: cruzar o código com o catálogo de anti-patterns, gerar o relatório e **parar** para a pessoa revisar.
3. **Refatoração**: reestruturar para MVC, corrigir os achados e provar que a aplicação continua de pé.

O projeto pode estar em qualquer linguagem e em qualquer nível de organização, de um monolito de quatro arquivos a um projeto que já tem pastas `models/` e `routes/`. O fluxo é o mesmo; o que muda é o que você encontra e quanto precisa mover.

## Regras de ouro

- **Nenhum arquivo do projeto muda antes do `y`.** Até a resposta à pergunta do fim da Fase 2, só leia e execute comandos de leitura. A única escrita permitida antes disso é o relatório da auditoria, que não é código do projeto. A pessoa precisa revisar o diagnóstico antes de aceitar uma reescrita grande, e não há como "desver" uma refatoração já aplicada.
- **Todo achado vem de código que você leu.** Cada finding cita `arquivo:linha` conferido na leitura, nunca estimado. Um relatório com linhas erradas perde a confiança da pessoa no restante dele.
- **Preserve o contrato externo.** Rotas, métodos HTTP, nomes dos campos essenciais, porta e comando de start continuam os mesmos, porque há clientes e testes que dependem deles. A exceção são as correções de segurança listadas no relatório (por exemplo, parar de devolver senha ou exigir autenticação numa rota administrativa); toda quebra de contrato desse tipo aparece no resumo da Fase 3, inclusive as que o relatório não previa.
- **Não faça commit, não apague dados e não toque em `.claude/`.** Bancos locais e a própria skill ficam intactos; scripts de seed só mudam para acompanhar a nova estrutura (imports, caminhos) e para tirar as senhas do código, que passam a vir de `SEED_PASSWORD` como no seed do boot (playbook, T01); os registros que inserem ou apagam continuam os mesmos. Quem commita é a pessoa, depois de revisar.
- **O relatório aprovado não muda na Fase 3.** Ele é o diagnóstico que a pessoa revisou na pausa; se a refatoração precisar de algo que ele não previa (outra quebra de contrato, outra transformação), registre o desvio no resumo da Fase 3, não no relatório.
- **Não use travessão nem meia-risca** nos textos que gerar; use `:` ou `,`.

## Referências

As referências trazem o conhecimento de domínio; este arquivo traz o fluxo. Leia cada uma **inteira** no início da fase indicada, não antes: assim o contexto fica livre para o código do projeto.

| Arquivo | Fase | O que traz |
|---|---|---|
| `references/project-analysis.md` | 1 | heurísticas para detectar linguagem, framework, versão, banco, domínio e arquitetura |
| `references/anti-patterns-catalog.md` | 2 | anti-patterns com sinais de detecção, severidade e APIs deprecated |
| `references/report-template.md` | 2 | formato exato do relatório de auditoria |
| `references/mvc-guidelines.md` | 3 | estrutura MVC alvo, responsabilidades e regras de dependência entre camadas |
| `references/refactoring-playbook.md` | 3 | transformações com código antes e depois, ordem segura e checklist de validação |

Os caminhos são relativos à pasta desta skill.

## Argumento: onde salvar o relatório

`$ARGUMENTS` é o caminho do arquivo do relatório da Fase 2, relativo ao diretório do projeto.

- Com argumento: use o caminho como veio (por exemplo `../reports/audit-project-1.md`).
- Sem argumento: use `<raiz do repositório git>/reports/audit-<nome da pasta do projeto>.md`. Fora de um repositório git, use `./reports/audit-<nome da pasta do projeto>.md`.

Crie a pasta se ela não existir e mostre o caminho final no fim da Fase 2.

## Fase 1: Análise

Leia `references/project-analysis.md`. Depois:

1. Leia os manifestos de dependência e o entry point.
2. Liste e conte os arquivos-fonte pelo critério da referência: esse número aparece no relatório e precisa bater com a realidade.
3. Determine linguagem, framework e versão, dependências relevantes, banco de dados e tabelas, domínio da aplicação (pelo nome das entidades e das rotas), arquitetura atual, comando de start e porta.
4. Monte o **inventário de endpoints**: método, caminho, `arquivo:linha` do handler, tipo (leitura, criação, alteração, destrutiva) e entrada necessária de cada rota. Guarde-o; ele é a base da linha de base e da validação da Fase 3.

Imprima o resumo neste formato, seguido do inventário de endpoints em tabela, e siga direto para a Fase 2, sem pausa. O resumo é texto da resposta, visível para a pessoa: tê-lo só no raciocínio não conta. Escreva-o antes de abrir as referências da Fase 2 e repita-o no topo da mensagem final da Fase 2, antes do relatório, porque em execução não interativa só a última mensagem é exibida.

```
================================
PHASE 1: PROJECT ANALYSIS
================================
Language:      <linguagem e versão>
Framework:     <framework e versão>
Dependencies:  <dependências relevantes>
Domain:        <domínio, com as entidades principais>
Architecture:  <arquitetura atual em uma frase: monolito, camadas parciais, ...>
Source files:  <N> files analyzed (~<L> lines)
DB tables:     <tabelas>
Entry point:   <arquivo> (start: <comando>, port <porta>)
Endpoints:     <N> routes
================================
```

## Fase 2: Auditoria

Leia `references/anti-patterns-catalog.md` e `references/report-template.md`. Depois:

1. Todo arquivo-fonte é lido inteiro e comparado com **todos** os sinais do catálogo, porque ler só os arquivos "suspeitos" deixa passar justamente os problemas espalhados, como segredos em arquivos de serviço ou N+1 escondido num helper. Quem lê depende do tamanho medido na Fase 1:
   - **Até cerca de 4.000 linhas de código-fonte: varredura direta.** Leia os arquivos no contexto principal.
   - **Acima disso: varredura delegada** (seção abaixo). Ler tudo no contexto principal consumiria a janela antes do relatório e da Fase 3, que precisa desse espaço para reescrever o código.
2. Verifique as APIs deprecated contra as versões declaradas no manifesto: uma API só é deprecated em relação a uma versão. Registre o equivalente moderno.
3. Ocorrências repetidas do mesmo problema viram **um** finding com todas as linhas, não um finding por linha. Classifique a severidade pela definição do catálogo.
4. Se sobrarem menos de 5 findings, refaça a varredura item a item do catálogo antes de concluir. Projetos legados quase sempre têm mais; mas não invente: se o código está limpo, o relatório diz isso.
5. Monte o relatório exatamente no formato do template, com os findings ordenados de CRITICAL para LOW, grave-o no caminho do argumento e imprima-o.

### Varredura delegada (projetos grandes)

1. Divida os arquivos-fonte em lotes de até cerca de 1.500 linhas, agrupados por diretório ou módulo, para que arquivos que se chamam fiquem no mesmo lote.
2. Lance um subagente `general-purpose` por lote, todos na mesma mensagem, para rodarem em paralelo. Não use o `Explore`: ele lê trechos, e a auditoria precisa do arquivo inteiro. O brief de cada subagente leva:
   - o caminho absoluto de `references/anti-patterns-catalog.md`, para ler inteiro;
   - o resumo da Fase 1 (stack, versões do manifesto, camadas e inventário de endpoints), sem o qual não dá para julgar arquitetura nem API deprecated;
   - os caminhos dos arquivos do lote, para ler inteiros, e a instrução de não ler fora do lote nem alterar nada;
   - o formato de retorno: uma linha por ocorrência com ID do catálogo, severidade, `arquivo:linha`, trecho de uma linha e o motivo; e, à parte, as suspeitas que dependem de arquivos de outro lote (por exemplo, um método chamado dentro de um loop cuja implementação pode fazer query).
3. Espere todos os subagentes terminarem antes de consolidar.
4. Consolide no contexto principal:
   - junte as ocorrências do mesmo anti-pattern num finding só;
   - resolva as suspeitas entre lotes lendo apenas os trechos citados;
   - confira as linhas de todo finding CRITICAL e HIGH lendo o trecho citado, porque subagentes também erram linha;
   - avalie os anti-patterns que só aparecem no conjunto (God Class, camadas misturadas, duplicação entre arquivos, estado global) com o mapa da Fase 1 e as ocorrências recebidas.
5. Sem ferramenta de subagente, processe os lotes em sequência: anote os achados de um lote antes de abrir o próximo e não releia arquivos já cobertos.

### Pausa obrigatória

Termine a fase com esta linha, sozinha:

```
Phase 2 complete. Proceed with refactoring (Phase 3)? [y/n]
```

Então **encerre o seu turno** e espere a resposta. Não comece a Fase 3 na mesma mensagem, nem crie arquivos "de preparação". A resposta `y`, `yes`, `s` ou `sim` libera a Fase 3. Qualquer outra resposta encerra a skill: diga onde está o relatório e que nada no projeto foi alterado.

## Fase 3: Refatoração

Leia `references/mvc-guidelines.md` e `references/refactoring-playbook.md`. Depois siga os passos em ordem.

### 1. Ponto de retorno

Rode `git status --short -- .` no diretório do projeto (o `-- .` limita a saída ao projeto, sem os arquivos de fora dele, como o relatório). Desconsidere `.claude/`; com outras alterações pendentes, mostre-as e peça uma nova confirmação antes de seguir: sem árvore limpa, a pessoa não consegue comparar nem desfazer a refatoração. Fora de um repositório git, avise que não há ponto de retorno e peça a mesma confirmação.

### 2. Linha de base

Antes de mexer no código, registre como a aplicação original se comporta:

1. Garanta as dependências num ambiente local do projeto (por exemplo `.venv` ou `npm install`), sem instalar nada global.
2. Suba a aplicação original em background com o comando de start da Fase 1.
3. Chame em `127.0.0.1` os endpoints do inventário, exceto os do tipo `destrutiva`, e anote o status de cada um. `DELETE` só sobre registros criados pela própria linha de base.
4. Derrube o processo.

Se a aplicação original não sobe, anote o erro: ele vira parte do relatório da Fase 3, e a validação compara só o que dá para comparar.

### 3. Estrutura alvo

Defina a estrutura pelas guidelines, partindo do que existe:

- **Monolito**: crie as camadas (config, models, controllers, views/routes, middlewares, composition root) e distribua o código.
- **Camadas parciais**: reaproveite e mova o que já existe; crie só a camada que falta e tire a lógica do lugar errado. Pastas com nome certo e responsabilidade errada contam como problema, não como solução.

### 4. Transformações

Aplique as transformações do playbook na ordem segura que ele define. Cubra todo finding CRITICAL e HIGH; resolva os MEDIUM e LOW que couberem na nova estrutura. Para cada finding, anote a transformação aplicada (ou o motivo de não ter sido aplicada): essa tabela vai no resumo final.

### 5. Entry point

Mantenha o comando de start e a porta originais. Se o código foi para uma nova pasta, deixe um entry point fino no lugar antigo (ou aponte o script de start para o novo composition root), para que quem já sabe subir o projeto continue sabendo.

Se o projeto tem README e a forma de subir ou de chamar a API mudou (variáveis de ambiente, `.env.example`, host, autenticação, credencial de desenvolvimento), atualize as instruções do README para refletir o projeto refatorado. Isso inclui `SEED_PASSWORD` sempre que algum seed cria usuários.

### 6. Validação

1. Suba a aplicação refatorada em background e espere a porta responder.
2. Chame em `127.0.0.1` os mesmos endpoints da linha de base, com as mesmas regras, e compare: o status deve ser o mesmo, salvo as mudanças de segurança documentadas no relatório. Toda rota que passou a exigir autenticação é chamada sem credencial, para confirmar a recusa (401/403); se não for destrutiva, é chamada também com a credencial de desenvolvimento definida no ambiente do processo, e deve devolver o status da linha de base. As demais destrutivas não são executadas e aparecem como não chamadas.
3. Revarra o código novo procurando os sinais dos findings CRITICAL e HIGH e confira o checklist de validação do playbook (seção 5).
4. Derrube o processo.

Se algo falhar, corrija e valide de novo, até três rodadas. Se ainda falhar, pare e relate a falha como ela é: um ✗ honesto vale mais que um ✓ que a pessoa vai descobrir falso ao subir a aplicação.

### 7. Resumo

Imprima:

```
================================
PHASE 3: REFACTORING COMPLETE
================================
## New Project Structure
<árvore dos diretórios e arquivos criados ou movidos>

## Changes
| Finding | Severity | Transformation |
|---|---|---|
| <título do finding> | <severidade> | <o que foi feito, ou por que não foi> |

## Validation
  ✓|✗ Application boots without errors
  ✓|✗ All endpoints respond correctly (<ok>/<chamados>; <N> destrutivos não executados)
  ✓|✗ Zero CRITICAL/HIGH anti-patterns remaining
  <quebras de contrato intencionais, se houver>

## MVC Checklist
  ✓|✗ <item do checklist "Fase 3: Refatoração">: <evidência (mvc-guidelines.md, seção 11)>

## How to run
<comando de start, variáveis de ambiente necessárias e porta>
================================
```

Use ✓ ou ✗ conforme o que de fato aconteceu na validação. Lembre que nada foi commitado.

## Outras stacks

O fluxo, a escala de severidade e a divisão em camadas valem para qualquer linguagem. O que varia por stack (sinais de detecção, nomes de arquivos, comandos de start e exemplos de código) está nas referências. Se a stack não tiver exemplo no playbook, aplique o princípio da transformação com os idiomas da linguagem e diga isso no resumo.
