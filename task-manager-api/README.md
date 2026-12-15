# task-manager-api

API de Task Manager em Python/Flask usada como entrada do desafio `refactor-arch`. Diferente dos outros projetos, este já possui alguma separação de camadas (`models/`, `routes/`, `services/`, `utils/`), mas ainda contém problemas arquiteturais e de qualidade.

## Como rodar

```bash
pip install -r requirements.txt
cp .env.example .env          # opcional: variáveis lidas por src/config/settings.py
export SEED_PASSWORD=<senha>  # senha dos usuários criados pelo seed
python seed.py
python app.py
```

A aplicação sobe em `http://127.0.0.1:5000` (`HOST` e `PORT` mudam isso). O `seed.py` apaga e popula o banco SQLite (`instance/tasks.db`, ou `DATABASE_URL`) com usuários, categorias e tasks de exemplo: **rode-o antes do primeiro boot**, caso contrário os endpoints vão retornar listas vazias.

Os três usuários do seed (`joao@email.com`, admin; `maria@email.com`; `pedro@email.com`) recebem a senha de `SEED_PASSWORD`. Sem a variável, cada um recebe uma senha aleatória, que não é exibida, e o seed avisa no log. Nenhuma senha fica no código.

Rotas administrativas (`DELETE` de tasks, categorias e usuários, gestão de usuários e relatórios) exigem o token devolvido por `POST /login` de um admin, enviado em `Authorization: Bearer <token>`.

Principais variáveis (lista completa em `.env.example`): `SECRET_KEY` (obrigatória com `APP_ENV=production`; ausente em desenvolvimento, uma chave aleatória é gerada a cada boot), `SEED_PASSWORD`, `DATABASE_URL`, `SMTP_URL` (ausente, os emails só vão para o log).
