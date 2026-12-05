# code-smells-project

API de E-commerce em Python/Flask usada como entrada do desafio `refactor-arch`, organizada em MVC dentro de `src/`.

## Como rodar

```bash
pip install -r requirements.txt
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000`. O banco SQLite (`loja.db`, na raiz do projeto) é criado no primeiro boot; com a tabela de produtos vazia, o seed insere produtos e usuários de exemplo.

As variáveis de ambiente estão em `.env.example`. As principais:

- `ADMIN_TOKEN`: libera as rotas administrativas com `Authorization: Bearer <token>`. Também vale o `token` devolvido pelo `POST /login` de um usuário do tipo `admin`.
- `SECRET_KEY`: chave de assinatura dos tokens de login; sem ela, uma chave aleatória é gerada a cada boot.
- `SEED_PASSWORD`: senha dos usuários criados pelo seed; sem ela, as senhas são aleatórias.
- `HOST`: `127.0.0.1` por padrão; use `HOST=0.0.0.0` para expor na rede (container).
- `APP_DEBUG=1`: liga o modo debug (só em desenvolvimento local).

## Estrutura

```text
app.py              entry point (python app.py)
src/app.py          composition root (create_app)
src/config/         leitura do ambiente
src/database.py     conexão por request, schema, seed e transações
src/models/         acesso a dados por entidade (produto, usuario, pedido)
src/services/       regras com várias tabelas, tokens e notificações
src/controllers/    fluxo de cada endpoint e validação de entrada
src/routes/         Blueprints por domínio
src/middlewares/    autenticação e handler central de erros
```
