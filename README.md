# deliver_fastapi

API backend para sistema de delivery e gerenciamento de pedidos construída com **FastAPI**, **SQLAlchemy** e **Alembic**.

> **Status do projeto:** Em desenvolvimento. A estrutura da API, a modelagem do banco de dados (`users`, `item_types`, `items`, `orders`, `order_items`), as migrações Alembic, os seeds SQL do cardápio, a autenticação OAuth2 com JWT (`login`, `refresh_token` e `get_current_user`), o cadastro de usuários, as rotas do cardápio (`/items`) e os endpoints de pedidos com adição/remoção de itens (`/orders`) já estão implementados.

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
│   │   ├── 66dbb2b8746a_initial_migration.py  # Migração inicial das tabelas
│   │   └── 9f3c1a2b4d8e_add_item_types.py     # Adiciona item_types e items.type_id
│   ├── env.py                                 # Configuração de metadata e execução do Alembic
│   ├── script.py.mako
│   └── README
├── database/
│   ├── connection.py                          # Engine SQLite (PRAGMA foreign_keys=ON), SessionLocal, Base e get_db()
│   ├── models.py                              # Modelos ORM (User, ItemType, Item, Order, OrderItem) e OrderStatus
│   ├── seed_item_types.sql                    # Seed idempotente das 6 categorias do cardápio
│   ├── seed_items.sql                         # Seed idempotente de 30 itens do cardápio
│   └── database.db                            # Banco SQLite local (ignorado pelo Git)
├── routes/
│   ├── auth_routes.py                         # Rotas de autenticação (/auth)
│   ├── item_routes.py                         # Rotas do cardápio e categorias (/items)
│   └── order_routes.py                        # Rotas de pedidos e itens do pedido (/orders)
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

## Banco de Dados, Migrações e Seeds

O banco de dados utiliza **SQLite**, configurado em `database/connection.py` (com `PRAGMA foreign_keys=ON` ativado em cada conexão) e `alembic.ini` apontando para `database/database.db`.

### Migrações (Alembic)

Para aplicar as migrações existentes (`66dbb2b8746a` e `9f3c1a2b4d8e`):

```bash
alembic upgrade head
```

Para gerar uma nova migração após alterar `database/models.py`:

```bash
alembic revision --autogenerate -m "descricao_da_migracao"
```

### Seeds iniciais do cardápio

Os arquivos SQL em `database/` são idempotentes e devem ser executados na seguinte ordem (primeiro categorias, depois itens):

1. `database/seed_item_types.sql` — insere 6 categorias (`Lanches`, `Pizzas`, `Japonesa`, `Acompanhamentos`, `Sobremesas`, `Bebidas`).
2. `database/seed_items.sql` — insere 30 itens vinculados às categorias criadas.

Você pode aplicá-los usando o módulo `sqlite3` do próprio Python:

```bash
python -c "import sqlite3, pathlib; conn = sqlite3.connect('database/database.db'); conn.executescript(pathlib.Path('database/seed_item_types.sql').read_text()); conn.executescript(pathlib.Path('database/seed_items.sql').read_text()); conn.close()"
```

### Modelos ORM (`database/models.py`)

- **`User` (`users`)**: `id`, `username` (único, indexado), `email` (único, indexado), `password_hash`, `active` (padrão `True`), `admin` (padrão `False`), `created_at`. Relaciona-se 1:N com `Order`.
- **`ItemType` (`item_types`)**: `id`, `name` (único, indexado, até 50 caracteres), `description` (opcional, até 255 caracteres). Relaciona-se 1:N com `Item`.
- **`Item` (`items`)**: `id`, `type_id` (FK `item_types.id`, opcional), `name`, `description` (opcional), `price` (`Numeric(10, 2)`), `available` (padrão `True`). Relaciona-se com `ItemType`.
- **`Order` (`orders`)**: `id`, `user_id` (FK `users.id`), `total_price` (`Numeric(10, 2)`, padrão `0.00`), `delivery_address`, `status` (`OrderStatus`: `pending`, `preparing`, `delivering`, `completed`, `cancelled`), `created_at`. Relaciona-se com `User` e `OrderItem` (`cascade="all, delete-orphan"`).
- **`OrderItem` (`order_items`)**: `id`, `order_id` (FK `orders.id`), `item_id` (FK `items.id`), `quantity` (padrão `1`), `unit_price` (`Numeric(10, 2)`). Relaciona-se com `Order` e `Item`.

---

## Schemas Pydantic (`schemas/schema.py`)

- **`UserSchema`**: `username` (3 a 50 caracteres), `email` (5 a 120 caracteres com validação de formato, convertido para minúsculas), `password` (6 a 72 caracteres, limitado a 72 bytes UTF-8 para compatibilidade com `bcrypt`). Espaços nas extremidades de `username` e `email` são removidos.
- **`UserResponseSchema`**: `id`, `username`, `email`, `active`, `admin` (omite `password_hash` nas respostas da API).
- **`RefreshTokenSchema`**: `refresh_token` (string não vazia).
- **`OrderItemSchema`**: `item_id` (inteiro `> 0`), `quantity` (inteiro entre `1` e `100`, padrão `1`).
- **`OrderItemResponseSchema`**: `id`, `item_id`, `quantity`, `unit_price`.
- **`OrderSchema`**: `delivery_address` (5 a 255 caracteres, sem espaços extras nas extremidades).
- **`OrderResponseSchema`**: `id`, `user_id`, `total_price`, `delivery_address`, `status`, `items` (`list[OrderItemResponseSchema]`), `created_at`.
- **`ItemTypeResponseSchema`**: `id`, `name`, `description`.
- **`ItemSchema`**: `name` (2 a 100 caracteres), `description` (opcional, até 255 caracteres), `price` (`Decimal > 0`, até 10 dígitos e 2 casas decimais), `available` (padrão `True`), `type_id` (inteiro `> 0`, opcional).
- **`ItemUpdateSchema`**: atualização parcial ou total de item com os mesmos campos e validações de `ItemSchema`, todos opcionais; campos obrigatórios no banco (`name`, `price`, `available`) rejeitam `null` explícito (`422`), permitindo `null` apenas para limpar `description` e `type_id`.
- **`ItemResponseSchema`**: `id`, `type_id`, `name`, `description`, `price`, `available`, `item_type` (`ItemTypeResponseSchema | None`).

---

## Segurança e Autenticação (`security.py`)

O módulo `security.py` implementa o fluxo OAuth2 Bearer e utilitários JWT (`oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")`):

- `hash_password(password: str) -> str`: gera hash `bcrypt` da senha em texto plano.
- `verify_password(plain_password: str, hashed_password: str) -> bool`: compara senha em texto plano com o hash armazenado (retorna `False` se exceder 72 bytes UTF-8, evitando erro do `bcrypt`).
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
| `POST` | `/auth/create_user` | Pública | Cadastra um novo usuário com `UserSchema` (HTTP `201`), normalizando o `email` para minúsculas e criando-o com `active=True` e `admin=False` por padrão. Verifica se `email` ou `username` já está em uso (inclusive em conflitos concorrentes, HTTP `400` `"Email or username already registered"`), gera o hash com `hash_password` e retorna `{"message": "User created successfully", "user": ...}` via `UserResponseSchema` (sem `password_hash`). |
| `POST` | `/auth/login` | Formulário OAuth2 | Recebe `OAuth2PasswordRequestForm` (`username` normalizado para minúsculas como `email` e `password`). Retorna `401` se inválido ou `403` se inativo; em caso de sucesso, retorna `access_token`, `refresh_token` e `token_type: "bearer"`. |
| `POST` | `/auth/refresh_token` | JSON (`RefreshTokenSchema`) | Recebe `{"refresh_token": "..."}` no corpo da requisição, valida o token com `expected_type="refresh"` via `get_user_from_token` e retorna um novo `access_token` (`token_type: "bearer"`). |

### Cardápio e Itens (`/items` — `routes/item_routes.py`)

> As rotas `GET` de `/items` são públicas. As rotas `POST`, `PUT` e `DELETE` exigem autenticação Bearer via `get_current_user` e perfil `admin=True` (retornam `403` para não-admins).

| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/items/` | Pública | Lista os itens do cardápio ordenados por `id` com `ItemResponseSchema` (incluindo `item_type`). Aceita os query parameters opcionais `type_id` (`int > 0`) e `only_available` (`bool`, padrão `False`). |
| `GET` | `/items/types` | Pública | Lista todas as categorias cadastradas em `item_types` ordenadas por `id` via `ItemTypeResponseSchema`. |
| `GET` | `/items/{item_id}` | Pública | Consulta os detalhes de um item específico com sua categoria (`ItemResponseSchema`). Retorna `404` (`"Item not found"`) se não existir. |
| `POST` | `/items/` | Bearer (`get_current_user`, admin) | Cadastra um novo item com `ItemSchema` (HTTP `201`), validando `type_id` quando informado (`404` se a categoria não existir). Retorna `{"message": "Item created successfully", "item": ...}`. |
| `PUT` | `/items/{item_id}` | Bearer (`get_current_user`, admin) | Atualiza parcial ou totalmente um item existente com `ItemUpdateSchema` (`exclude_unset=True`), validando `type_id` quando enviado (`404` se item ou categoria não existir). Retorna `{"message": "Item {item.id} updated successfully", "item": ...}`. |
| `DELETE` | `/items/{item_id}` | Bearer (`get_current_user`, admin) | Remove um item do cardápio (`404` se não existir). Caso o item esteja vinculado a algum `OrderItem`, retorna `400` (`"Item is linked to existing orders and cannot be deleted; mark it as unavailable instead"`). |

### Pedidos (`/orders` — `routes/order_routes.py`)

> Todas as rotas de `/orders` exigem autenticação Bearer via `get_current_user` e serializam os pedidos com `OrderResponseSchema` (incluindo a lista `items`).

| Método | Rota | Autenticação | Descrição |
| :--- | :--- | :--- | :--- |
| `GET` | `/orders/` | Bearer (`get_current_user`) | Lista todos os pedidos caso `current_user.admin` seja `True`, ou apenas os pedidos do usuário autenticado (`Order.user_id == current_user.id`). |
| `POST` | `/orders/` | Bearer (`get_current_user`) | Cria um novo pedido (HTTP `201`) com `OrderSchema` (`delivery_address`), definindo `user_id=current_user.id`, `total_price=0.00` no servidor e `status=OrderStatus.PENDING`. Retorna `{"message": "Order created successfully", "order": ...}`. |
| `GET` | `/orders/{order_id}` | Bearer (`get_current_user`) | Consulta um pedido pelo `order_id`. Retorna `404` (`"Order not found"`) se não existir ou `403` (`"Not authorized to access this order"`) se não pertencer ao usuário (exceto admins). |
| `POST` | `/orders/cancel/{order_id}` | Bearer (`get_current_user`) | Cancela um pedido pelo `order_id`, alterando o status para `OrderStatus.CANCELLED`. Retorna `404` (`"Order not found"`), `403` (`"Not authorized to cancel this order"`) ou `400` (`"Only pending orders can be canceled"`) se o status não for `OrderStatus.PENDING`. |
| `PUT` | `/orders/update_status/{order_id}` | Bearer (`get_current_user`, admin) | Atualiza o status de um pedido recebendo `new_status` (`OrderStatus`) como query parameter. Restrito a administradores (`403` `"Not authorized to update order status"`), retorna `404` se não existir e `400` para estados finais (`completed`/`cancelled`), status repetido, transições regressivas (ex.: `delivering` para `pending`) ou tentativa de avançar pedido sem itens a partir de `pending`. |
| `POST` | `/orders/{order_id}/items` | Bearer (`get_current_user`) | Adiciona um item (`OrderItemSchema`: `item_id`, `quantity`) a um pedido `pending` (HTTP `201`), validando permissão do usuário (`403`), existência (`404`) e disponibilidade (`400` se `available=False`). Se o item já estiver no pedido, soma a quantidade e atualiza `unit_price` para o preço atual do `Item`; recalcula `total_price` no servidor e retorna o pedido atualizado. |
| `DELETE` | `/orders/{order_id}/items/{item_id}` | Bearer (`get_current_user`) | Remove um item de um pedido `pending`, validando permissão do usuário (`403`) e existência do item no pedido (`404` `"Item not found in this order"`). Recalcula `total_price` no servidor e retorna o pedido atualizado. |

---

## Estado Atual e Próximos Passos

- **Já implementado:**
  - Aplicação FastAPI (`main.py`) com roteadores `/auth`, `/items` e `/orders` e dependências fixadas em `requirements.txt`.
  - Conexão SQLite com `PRAGMA foreign_keys=ON`, modelos ORM (`User`, `ItemType`, `Item`, `Order`, `OrderItem`), migrações Alembic (`66dbb2b8746a`, `9f3c1a2b4d8e`) e seeds SQL (`seed_item_types.sql`, `seed_items.sql`).
  - Segurança com `bcrypt`, OAuth2 Bearer, tokens JWT (`access` e `refresh`), `get_user_from_token` e `get_current_user` (`security.py`).
  - Schemas de entrada e resposta com validações para usuários, tokens, categorias, itens e pedidos (`schemas/schema.py`).
  - Cadastro de usuário (ocultando `password_hash`), login, renovação de access token com `refresh_token`, consulta pública e CRUD administrativo de itens (`/items`), e rotas protegidas de pedidos com gerenciamento de itens e recálculo automático do total (`/orders`).
- **Em aberto / Próximas evoluções esperadas:**
  - Suíte de testes automatizados (`pytest` + `httpx`) cobrindo autenticação, permissões, cardápio e ciclo de vida dos pedidos.
  - Endpoints administrativos para criação/edição/remoção de categorias (`ItemType`), caso seja necessário gerenciá-las via API além dos seeds SQL.
