# deliver_fastapi

API backend para sistema de delivery e gerenciamento de pedidos construída com **FastAPI**, **SQLAlchemy** e **Alembic**.

> **Status do projeto:** Em desenvolvimento. A estrutura da API, a modelagem do banco de dados, a migração inicial, a autenticação OAuth2 com JWT (`login`, `refresh_token` e `get_current_user`), o cadastro de usuários e os endpoints de criação, listagem, consulta, cancelamento e atualização de status de pedidos já estão implementados.

---

## Tecnologias Utilizadas

- **Python** 3.12+
- **FastAPI** — framework web para construção da API e autenticação OAuth2 (`OAuth2PasswordBearer`, `OAuth2PasswordRequestForm`)
- **Uvicorn** — servidor ASGI para execução da aplicação
- **Pydantic** — validação e serialização de dados (`Field`, `field_validator`, `ConfigDict`)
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
│   ├── connection.py                          # Engine SQLite (PRAGMA foreign_keys=ON), SessionLocal, Base e get_db()
│   ├── models.py                              # Modelos ORM (User, Item, Order, OrderItem) e OrderStatus
│   └── database.db                            # Banco SQLite local (ignorado pelo Git)
├── routes/
│   ├── auth_routes.py                         # Rotas de autenticação (/auth)
│   └── order_routes.py                        # Rotas de pedidos (/orders)
├── schemas/
│   └── schema.py                              # Schemas Pydantic de entrada e resposta
├── .env                                       # Variáveis de ambiente locais (ignorado pelo Git)
├── .gitignore
├── alembic.ini                                # Configuração do Alembic
├── main.py                                    # Instância principal do FastAPI e inclusão das rotas
├── requirements.txt                           # Dependências do projeto com versões fixadas
├── security.py                                # Hash bcrypt, JWT (access/refresh) e dependências de autenticação
└── README.md
```

---

## Configuração do Ambiente

### 1. Ambiente virtual e dependências

Crie o ambiente virtual e instale as dependências listadas em `requirements.txt`:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto (caso `SECRET_KEY` não esteja definida, `security.py` emite um `RuntimeWarning` e utiliza um valor temporário apenas para desenvolvimento):

```env
SECRET_KEY=sua_chave_secreta_aqui
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
```

| Variável | Descrição | Fallback em desenvolvimento (`security.py`) |
| :--- | :--- | :--- |
| `SECRET_KEY` | Chave usada para assinar e validar tokens JWT | `"chave-temporaria-desenvolvimento"` (com aviso) |
| `ALGORITHM` | Algoritmo de assinatura JWT | `"HS256"` |
| `ACCESS_TOKEN_EXPIRE_MINUTES` | Tempo de expiração do access token em minutos | `30` |

---

## Banco de Dados e Migrações

O banco de dados utiliza **SQLite**, configurado em `database/connection.py` (com `PRAGMA foreign_keys=ON` ativado em cada conexão) e `alembic.ini` apontando para `database/database.db`.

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

- **`UserSchema`**: `username` (3 a 50 caracteres), `email` (5 a 120 caracteres com validação de formato), `password` (6 a 72 caracteres, limitado a 72 bytes UTF-8 para compatibilidade com `bcrypt`). Espaços nas extremidades de `username` e `email` são removidos.
- **`UserResponseSchema`**: `id`, `username`, `email`, `active`, `admin` (omite `password_hash` nas respostas da API).
- **`RefreshTokenSchema`**: `refresh_token` (string não vazia).
- **`OrderSchema`**: `total_price` (`Decimal` maior que `0`, até 10 dígitos e 2 casas decimais), `delivery_address` (5 a 255 caracteres, sem espaços extras nas extremidades).
- **`OrderResponseSchema`**: `id`, `user_id`, `total_price`, `delivery_address`, `status`, `created_at`.

---

## Segurança e Autenticação (`security.py`)

O módulo `security.py` implementa o fluxo OAuth2 Bearer e utilitários JWT (`oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")`):

- `hash_password(password: str) -> str`: gera hash `bcrypt` da senha em texto plano.
- `verify_password(plain_password: str, hashed_password: str) -> bool`: compara senha em texto plano com o hash armazenado.
- `create_access_token(data: dict, expires_delta: timedelta | None = None) -> str`: cria um token JWT com `exp` em UTC e claim `"type": "access"`.
- `create_refresh_token(data: dict, expires_delta: timedelta | None = None) -> str`: cria um token JWT com expiração padrão de `7` dias e claim `"type": "refresh"`.
- `decode_token(token: str, expected_type: str | None = None) -> dict`: decodifica o JWT e valida o campo `type` quando informado.
- `get_user_from_token(token, db, expected_type="access") -> User`: valida um JWT do tipo esperado, busca o usuário pelo `sub` (email) e retorna `401` para credenciais inválidas ou `403` (`"Inactive user"`) para usuário inativo.
- `get_current_user(token, db) -> User`: dependência FastAPI que delega para `get_user_from_token(..., expected_type="access")`.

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
| `GET` | `/auth/` | Bearer (`get_current_user`) | Retorna confirmação de autenticação e os dados do usuário via `UserResponseSchema` (`id`, `username`, `email`, `active`, `admin`). |
| `POST` | `/auth/create_user` | Pública | Cadastra um novo usuário com `UserSchema` (HTTP `201`), criando-o com `active=True` e `admin=False` por padrão. Verifica se `email` ou `username` já está em uso (HTTP `400` `"Email or username already registered"`), gera o hash com `hash_password` e retorna `{"message": "User created successfully", "user": ...}` via `UserResponseSchema` (sem `password_hash`). |
| `POST` | `/auth/login` | Formulário OAuth2 | Recebe `OAuth2PasswordRequestForm` (`username` usado como `email` e `password`). Retorna `401` se inválido ou `403` se inativo; em caso de sucesso, retorna `access_token`, `refresh_token` e `token_type: "bearer"`. |
| `POST` | `/auth/refresh_token` | JSON (`RefreshTokenSchema`) | Recebe `{"refresh_token": "..."}` no corpo da requisição, valida o token com `expected_type="refresh"` via `get_user_from_token` e retorna um novo `access_token` (`token_type: "bearer"`). |

### Pedidos (`/orders` — `routes/order_routes.py`)

> Todas as rotas de `/orders` exigem autenticação Bearer via `get_current_user` e serializam os pedidos com `OrderResponseSchema`.

| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/orders/` | Bearer (`get_current_user`) | Lista todos os pedidos caso `current_user.admin` seja `True`, ou apenas os pedidos do usuário autenticado (`Order.user_id == current_user.id`). |
| `POST` | `/orders/` | Bearer (`get_current_user`) | Cria um novo pedido (HTTP `201`) com `OrderSchema` (`total_price`, `delivery_address`), associando automaticamente `user_id=current_user.id` e `status=OrderStatus.PENDING`. Retorna `{"message": "Order created successfully", "order": ...}`. |
| `GET` | `/orders/{order_id}` | Bearer (`get_current_user`) | Consulta um pedido pelo `order_id`. Retorna `404` (`"Order not found"`) se não existir ou `403` (`"Not authorized to access this order"`) se não pertencer ao usuário (exceto admins). |
| `POST` | `/orders/cancel/{order_id}` | Bearer (`get_current_user`) | Cancela um pedido pelo `order_id`, alterando o status para `OrderStatus.CANCELLED`. Retorna `404` (`"Order not found"`), `403` (`"Not authorized to cancel this order"`) ou `400` (`"Only pending orders can be canceled"`) se o status não for `OrderStatus.PENDING`. |
| `PUT` | `/orders/update_status/{order_id}` | Bearer (`get_current_user`, admin) | Atualiza o status de um pedido recebendo `new_status` (`OrderStatus`) como query parameter. Restrito a administradores (`403` `"Not authorized to update order status"`), retorna `404` se não existir e `400` se o pedido já estiver em estado final (`completed` ou `cancelled`). |

---

## Estado Atual e Próximos Passos

- **Já implementado:**
  - Aplicação FastAPI (`main.py`) com roteadores `/auth` e `/orders` e dependências fixadas em `requirements.txt`.
  - Conexão SQLite com `PRAGMA foreign_keys=ON`, modelos ORM (`User`, `Item`, `Order`, `OrderItem`) e migração inicial Alembic (`66dbb2b8746a`).
  - Segurança com `bcrypt`, OAuth2 Bearer, tokens JWT (`access` e `refresh`), `get_user_from_token` e `get_current_user` (`security.py`).
  - Schemas de entrada e resposta com validações (`UserSchema`, `UserResponseSchema`, `RefreshTokenSchema`, `OrderSchema`, `OrderResponseSchema`).
  - Cadastro de usuário (ocultando `password_hash`), login, renovação de access token com `refresh_token` e rotas protegidas de criação, listagem, consulta, cancelamento e atualização de status (admin) de pedidos.
- **Em aberto / Próximas evoluções esperadas:**
  - Endpoints CRUD para gerenciamento de itens (`Item`) e associação de itens ao pedido (`OrderItem`), calculando `total_price` no servidor.
  - Suíte de testes automatizados (`pytest` + `httpx`) cobrindo autenticação, permissões e ciclo de vida dos pedidos.
