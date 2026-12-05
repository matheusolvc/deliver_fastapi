# deliver_fastapi

API backend para sistema de delivery e gerenciamento de pedidos construída com **FastAPI**, **SQLAlchemy** e **Alembic**.

> **Status do projeto:** Em desenvolvimento. A estrutura da API, a modelagem do banco de dados, a migração inicial, a autenticação OAuth2 com JWT (`login`, `refresh_token` e `get_current_user`), o cadastro de usuários e os endpoints iniciais de criação e consulta de pedidos já estão implementados.

---

## Tecnologias Utilizadas

- **Python** 3.12+
- **FastAPI** — framework web para construção da API e autenticação OAuth2 (`OAuth2PasswordBearer`, `OAuth2PasswordRequestForm`)
- **Uvicorn** — servidor ASGI para execução da aplicação
- **Pydantic** — validação e serialização de dados
- **SQLAlchemy** — ORM e gerenciamento de sessões com banco **SQLite**
- **Alembic** — versionamento e migrações de schema do banco de dados
- **Passlib + bcrypt** — hash e verificação segura de senhas
- **python-jose** — geração e validação de tokens JWT
- **python-dotenv** — carregamento de variáveis de ambiente a partir de `.env`
- **python-multipart** — suporte a formulários (`OAuth2PasswordRequestForm` no login)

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
│   └── schema.py                              # Schemas Pydantic (UserSchema, UserLoginSchema, OrderSchema)
├── .env                                       # Variáveis de ambiente locais (ignorado pelo Git)
├── .gitignore
├── alembic.ini                                # Configuração do Alembic
├── main.py                                    # Instância principal do FastAPI e inclusão das rotas
├── security.py                                # Hash bcrypt, JWT (access/refresh) e get_current_user
└── README.md
```

---

## Configuração do Ambiente

### 1. Ambiente virtual e dependências

> Ainda não há um arquivo `requirements.txt` no repositório; instale as dependências utilizadas pelo projeto diretamente no ambiente virtual:

```bash
python3 -m venv venv
source venv/bin/activate
pip install fastapi uvicorn sqlalchemy alembic pydantic python-dotenv passlib bcrypt python-jose python-multipart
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
| `SECRET_KEY` | Chave usada para assinar e validar tokens JWT | `"chave-temporaria-desenvolvimento"` |
| `ALGORITHM` | Algoritmo de assinatura JWT | `"HS256"` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tempo de expiração do access token em minutos | `30` |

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
- **`Order` (`orders`)**: `id`, `user_id` (FK `users.id`), `total_price` (`Numeric(10, 2)`, padrão `0.00`), `delivery_address`, `status` (`OrderStatus`: `pending`, `preparing`, `delivering`, `completed`, `cancelled`), `created_at`. Relaciona-se com `User` e `OrderItem` (`cascade="all, delete-orphan"`).
- **`OrderItem` (`order_items`)**: `id`, `order_id` (FK `orders.id`), `item_id` (FK `items.id`), `quantity` (padrão `1`), `unit_price` (`Numeric(10, 2)`).

---

## Schemas Pydantic (`schemas/schema.py`)

- **`UserSchema`**: `username`, `email`, `password`, `active` (padrão `True`), `admin` (padrão `False`).
- **`UserLoginSchema`**: `email`, `password`.
- **`OrderSchema`**: `user_id`, `total_price` (`Decimal`), `delivery_address`, `status` (`OrderStatus`, padrão `OrderStatus.PENDING`).

---

## Segurança e Autenticação (`security.py`)

O módulo `security.py` implementa o fluxo OAuth2 Bearer e utilitários JWT (`oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")`):

- `hash_password(password: str) -> str`: gera hash `bcrypt` da senha em texto plano.
- `verify_password(plain_password: str, hashed_password: str) -> bool`: compara senha em texto plano com o hash armazenado.
- `create_access_token(data: dict, expires_delta: timedelta | None = None) -> str`: cria um token JWT com `exp` em UTC e claim `"type": "access"`.
- `create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str`: cria um token JWT com expiração padrão de `7` dias e claim `"type": "refresh"`.
- `decode_token(token: str, expected_type: str | None = None) -> dict`: decodifica o JWT e valida o campo `type` quando informado.
- `get_current_user(token, db) -> User`: dependência FastAPI que valida o access token (`expected_type="access"`), busca o usuário pelo `sub` (email) e retorna `401` para credenciais inválidas ou `403` (`"Inactive user"`) para usuário inativo.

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

| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/auth/` | Bearer (`get_current_user`) | Retorna confirmação de autenticação e os dados básicos do usuário autenticado (`id`, `username`, `email`, `admin`). |
| `POST` | `/auth/create_user` | Pública | Cadastra um novo usuário com `UserSchema`. Verifica se o `email` já está em uso (HTTP `400` `"Email already registered"`), gera o hash com `hash_password` e retorna `{"message": "User created successfully", "user": ...}`. |
| `POST` | `/auth/login` | Formulário OAuth2 | Recebe `OAuth2PasswordRequestForm` (`username` usado como `email` e `password`). Retorna `401` se inválido ou `403` se inativo; em caso de sucesso, retorna `access_token`, `refresh_token` e `token_type: "bearer"`. |
| `POST` | `/auth/refresh_token` | Bearer (`get_current_user`) | Emite um novo `access_token` (`token_type: "bearer"`) para o usuário autenticado via `get_current_user`. |

### Pedidos (`/orders` — `routes/order_routes.py`)

| Método | Rota | Descrição |
| :--- | :--- | :--- |
| `GET` | `/orders/` | Rota inicial de pedidos. Retorna `{"message": "Access to orders route"}`. |
| `POST` | `/orders/` | Cria um novo pedido a partir de `OrderSchema` (`user_id`, `total_price`, `delivery_address`, `status`) e retorna `{"message": "Order created successfully", "order": ...}`. |
| `GET` | `/orders/{order_id}` | Consulta um pedido pelo `order_id`. Retorna `{"order": ...}` ou HTTP `404` (`"Order not found"`). |

---

## Estado Atual e Próximos Passos

- **Já implementado:**
  - Aplicação FastAPI (`main.py`) com roteadores `/auth` e `/orders`.
  - Conexão SQLite, modelos ORM (`User`, `Item`, `Order`, `OrderItem`) e migração inicial Alembic (`66dbb2b8746a`).
  - Segurança com `bcrypt`, OAuth2 Bearer, tokens JWT (`access` e `refresh`) e dependência `get_current_user` (`security.py`).
  - Schemas `UserSchema`, `UserLoginSchema` e `OrderSchema` (`schemas/schema.py`).
  - Cadastro de usuário, login, renovação de access token, criação de pedido e consulta de pedido por ID.
- **Em aberto / Próximas evoluções esperadas:**
  - Proteger as rotas de `/orders` com `get_current_user` e validar existência do `user_id` / permissões.
  - Endpoints CRUD para gerenciamento de itens (`Item`) e associação de itens ao pedido (`OrderItem`).
  - Atualização e cancelamento de status de pedidos (`OrderStatus`), além de listagem de pedidos.
  - Endpoint de refresh que valide explicitamente um token do tipo `"refresh"` (usando `decode_token(..., expected_type="refresh")`).
  - Schema de resposta para usuário que não exponha `password_hash` no retorno de `POST /auth/create_user`.
  - Criação de `requirements.txt` ou `pyproject.toml` para travar dependências.
