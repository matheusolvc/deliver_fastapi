# deliver_fastapi

API backend para sistema de delivery e gerenciamento de pedidos construída com **FastAPI**, **SQLAlchemy** e **Alembic**.

> **Status do projeto:** Em desenvolvimento inicial. A estrutura da API, a modelagem do banco de dados, a migração inicial, os utilitários de segurança (bcrypt + JWT) e o cadastro de usuários já estão implementados.

---

## Tecnologias Utilizadas

- **Python** 3.12+
- **FastAPI** — framework web para construção da API
- **Uvicorn** — servidor ASGI para execução da aplicação
- **Pydantic** — validação e serialização de dados
- **SQLAlchemy** — ORM e gerenciamento de sessões com banco **SQLite**
- **Alembic** — versionamento e migrações de schema do banco de dados
- **Passlib + bcrypt** — hash e verificação segura de senhas
- **python-jose** — geração de tokens JWT
- **python-dotenv** — carregamento de variáveis de ambiente a partir de `.env`

---

## Estrutura do Projeto

```text
deliver_fastapi/
├── alembic/
│   ├── versions/
│   │   └── 66dbb2b8746a_initial_migration.py  # Migração inicial das tabelas
│   ├── env.py                                 # Configuração de metadata e execução do Alembic
│   ├── script.py.mako
│   └── README
├── database/
│   ├── connection.py                          # Engine SQLite, SessionLocal, Base e get_db()
│   ├── models.py                              # Modelos ORM (User, Item, Order, OrderItem) e OrderStatus
│   └── database.db                            # Banco SQLite local (ignorado pelo Git)
├── routes/
│   ├── auth_routes.py                         # Rotas de autenticação (/auth)
│   └── order_routes.py                        # Rotas de pedidos (/orders)
├── schemas/
│   └── schema.py                              # Schemas Pydantic (UserSchema)
├── .env                                       # Variáveis de ambiente locais (ignorado pelo Git)
├── .gitignore
├── alembic.ini                                # Configuração do Alembic
├── main.py                                    # Instância principal do FastAPI e inclusão das rotas
├── security.py                                # Hash de senha (bcrypt) e geração de JWT
└── README.md
```

---

## Configuração do Ambiente

### 1. Ambiente virtual e dependências

> Ainda não há um arquivo `requirements.txt` no repositório; instale as dependências utilizadas pelo projeto diretamente no ambiente virtual:

```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlalchemy alembic pydantic python-dotenv passlib bcrypt python-jose
```

### 2. Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto (há valores padrão de fallback definidos em `security.py` apenas para desenvolvimento):

```env
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

| Variável | Descrição | Fallback em desenvolvimento (`security.py`) |
| :--- | :--- | :--- |
| `SECRET_KEY` | Chave usada para assinar tokens JWT | `"chave-temporaria-desenvolvimento"` |
| `ALGORITHM` | Algoritmo de assinatura JWT | `"HS256"` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tempo de expiração do token em minutos | `30` |

---

## Banco de Dados e Migrações

O banco de dados utiliza **SQLite**, configurado em `database/connection.py` e `alembic.ini` apontando para `database/database.db`.

Para aplicar as migrações existentes:

```bash
alembic upgrade head
```

Para gerar uma nova migração após alterar `database/models.py`:

```bash
alembic revision --autogenerate -m "descricao_da_migracao"
```

### Modelos ORM (`database/models.py`)

- **`User` (`users`)**: `id`, `username` (único), `email` (único), `password_hash`, `active` (padrão `True`), `admin` (padrão `False`), `created_at`. Relaciona-se 1:N com `Order`.
- **`Item` (`items`)**: `id`, `name`, `description` (opcional), `price` (`Numeric(10, 2)`), `available` (padrão `True`).
- **`Order` (`orders`)**: `id`, `user_id` (FK `users.id`), `total_price` (`Numeric(10, 2)`), `delivery_address`, `status` (`OrderStatus`: `pending`, `preparing`, `delivering`, `completed`, `cancelled`), `created_at`. Relaciona-se com `User` e `OrderItem` (`cascade="all, delete-orphan"`).
- **`OrderItem` (`order_items`)**: `id`, `order_id` (FK `orders.id`), `item_id` (FK `items.id`), `quantity` (padrão `1`), `unit_price` (`Numeric(10, 2)`).

---

## Segurança (`security.py`)

O módulo `security.py` implementa as funções utilitárias de autenticação:

- `hash_password(password: str) -> str`: gera hash `bcrypt` da senha em texto plano.
- `verify_password(plain_password: str, hashed_password: str) -> bool`: compara senha em texto plano com o hash armazenado.
- `create_access_token(data: dict, expires_delta: timedelta | None = None) -> str`: cria um token JWT assinado com expiração (`exp`) em UTC.

---

## Executando a API

Com o ambiente virtual ativado, inicie o servidor de desenvolvimento a partir da raiz do projeto:

```bash
uvicorn main:app --reload
```

Após iniciar, a documentação interativa gerada pelo FastAPI fica disponível em:

- **Swagger UI:** `http://127.0.0.1:8000/docs`
- **ReDoc:** `http://127.0.0.1:8000/redoc`

---

## Endpoints Disponíveis

### Autenticação (`/auth` — `routes/auth_routes.py`)

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/auth/` | Rota inicial de verificação. Retorna `{"message": "You're authenticated"}`. |
| `POST` | `/auth/create_user` | Cadastra um novo usuário a partir de `UserSchema` (`username`, `email`, `password`, `active`, `admin`). Verifica se o `email` já está em uso (HTTP `400` `"Email already registered"`), armazena a senha com `hash_password` e retorna `{"message": "User created successfully", "user": ...}`. |

### Pedidos (`/orders` — `routes/order_routes.py`)

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/orders/` | Rota inicial de pedidos. Retorna `{"message": "Access to orders route"}`. |

---

## Estado Atual e Próximos Passos

- **Já implementado:**
  - Aplicação FastAPI inicial (`main.py`) com roteadores `/auth` e `/orders`.
  - Conexão SQLite, modelos ORM (`User`, `Item`, `Order`, `OrderItem`) e migração inicial Alembic (`66dbb2b8746a`).
  - Utilitários de hash (`bcrypt`) e geração de JWT (`security.py`).
  - Schema `UserSchema` e endpoint `POST /auth/create_user`.
- **Em aberto / Próximas evoluções esperadas:**
  - Endpoint de login e proteção de rotas utilizando `verify_password` e `create_access_token`.
  - Endpoints CRUD para gerenciamento de itens (`Item`) e pedidos (`Order` / `OrderItem`).
  - Schema de resposta para usuário que não exponha `password_hash` no retorno de `POST /auth/create_user`.
  - Criação de `requirements.txt` ou `pyproject.toml` para travar dependências.
