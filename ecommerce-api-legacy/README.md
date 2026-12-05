# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

As variáveis de ambiente aceitas estão em `.env.example`. As rotas administrativas (`GET /api/admin/financial-report` e `DELETE /api/users/:id`) exigem `Authorization: Bearer <ADMIN_TOKEN>`; sem `ADMIN_TOKEN` definido, elas recusam todas as chamadas.

```bash
ADMIN_TOKEN=um-token-local npm start
```

Sem `PAYMENT_GATEWAY_KEY`, o checkout usa um gateway de pagamento FAKE de desenvolvimento (aprova cartões que começam com 4). Com `APP_ENV=production`, a aplicação não sobe sem a chave real.

Exemplos de requisições estão em `api.http`.

## Estrutura

```text
src/
├── app.js            composition root e entry point
├── config/           leitura do ambiente e logger
├── database.js       conexão (Promises), transação, schema e seed
├── errors.js         erros de domínio com status HTTP
├── validators.js     validação de entrada
├── models/           acesso a dados por entidade
├── services/         checkout, relatório e gateway de pagamento
├── controllers/      fluxo de cada endpoint
├── routes/           rotas por domínio
├── middlewares/      autenticação, erro central
└── utils/            hash de senha, máscara de cartão
```
