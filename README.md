# AI Sales Agent

An AI-powered sales assistant built with FastAPI, Google Gemini, PostgreSQL, RAG, and Model Context Protocol (MCP).

AI Sales Agent helps customers discover products, check product availability, and get product recommendations through natural language conversations. It also supports user authentication, role-based access control, and persistent chat history.

## Features

### AI-Powered Chat
- Natural language conversations with customers.
- Google Gemini integration.
- Product-aware responses.
- Tool calling for product search and availability checking.
- Persistent conversation history.

### Product Catalog API
- Create, read, update, and deactivate products.
- Product search and filtering.
- Category and price filtering.
- Stock and availability information.
- Pagination.

### Authentication & Authorization
- User registration and login.
- Password hashing with Argon2.
- JWT-based authentication.
- Role-based access control.
- Admin and customer roles.

### Retrieval-Augmented Generation (RAG)
- Product information ingestion.
- Google Gemini embeddings.
- Vector storage with PostgreSQL and pgvector.
- Semantic product search.
- Retrieved product context for AI responses.

### Model Context Protocol (MCP)
- Product search tool.
- Product availability tool.
- Product catalog resource.
- Product recommendation prompt.
- Streamable HTTP MCP server.
- MCP STDIO entry point.

## Technology Stack

| Category | Technology |
|---|---|
| Backend | Python, FastAPI |
| LLM | Google Gemini |
| Embeddings | Google Gemini Embeddings |
| Database | PostgreSQL |
| Vector Search | pgvector |
| ORM | SQLAlchemy |
| Migrations | Alembic |
| Authentication | JWT, Argon2 |
| AI Tool Integration | MCP |
| Package Management | uv |
| Testing | pytest, pytest-asyncio, pytest-cov |
| Containerization | Docker, Docker Compose |

## Project Architecture

The project follows a layered architecture:

```text
src/ai_sales_agent/
│
├── auth/                 # Authentication dependencies
├── core/                 # Security and exception handling
├── db/                   # Database models and dependencies
├── integrations/
│   ├── llm/              # Gemini and embedding providers
│   └── mcp_server.py     # MCP server and tools
├── repositories/         # Database operations
├── routers/              # FastAPI API endpoints
├── schemas/              # Request and response schemas
├── scripts/              # Admin seeding and RAG ingestion
├── services/             # Business logic
├── config.py             # Application settings
├── main.py               # FastAPI application
└── mcp_stdio.py          # MCP STDIO entry point

alembic/                  # Database migrations
tests/                    # Automated tests
Dockerfile
docker-compose.yml
pyproject.toml
uv.lock
README.md
```

## Prerequisites

Make sure you have:

- Python 3.12 or later
- uv
- Docker Desktop
- Google Gemini API key

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/jahan257-create/ai-sales-agent.git
cd ai-sales-agent
```

### 2. Install dependencies

```bash
uv sync
```

### 3. Configure environment variables

Create a `.env` file in the project root.

```env
APP_NAME=AI Sales Agent
DEBUG=false

GEMINI_API_KEY=your_gemini_api_key
LLM_MODEL=gemini-2.5-flash

DATABASE_URL=postgresql+asyncpg://postgres:your_password@db:5432/sales_agent

BOOTSTRAP_ADMIN_EMAIL=admin@example.com
BOOTSTRAP_ADMIN_FULL_NAME=System Admin
BOOTSTRAP_ADMIN_PASSWORD=change_this_password
```

Use your own database credentials and Gemini API key. Never commit your actual `.env` file or secrets to GitHub.

### 4. Start the application with Docker

```bash
docker compose up --build -d
```

### 5. Run database migrations

```bash
docker compose exec api uv run alembic upgrade head
```

### 6. Create the bootstrap admin

```bash
docker compose exec api uv run python -m ai_sales_agent.scripts.seed_admin
```

### 7. Ingest product embeddings

```bash
docker compose exec api uv run python -m ai_sales_agent.scripts.ingest_product_embeddings
```

### 8. Access the application

Once the application is running:

- API Base URL: `http://localhost:8000`
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`
- MCP endpoint: `http://localhost:8000/mcp`

## Running Tests

Run the automated test suite:

```bash
uv run pytest -v
```

Run tests with coverage:

```bash
uv run pytest -v --cov=ai_sales_agent --cov-report=term-missing
```

The project currently has 53 passing automated tests.

## Database Migrations

Create a new migration:

```bash
uv run alembic revision --autogenerate -m "migration description"
```

Apply migrations:

```bash
uv run alembic upgrade head
```

Check the current migration:

```bash
uv run alembic current
```

For Docker-based development, run Alembic commands inside the API container.

## MCP Integration

The project exposes an MCP server with the following capabilities:

| Type | Name | Purpose |
|---|---|---|
| Tool | `search_products` | Search and filter products |
| Tool | `check_product_availability` | Check product stock |
| Resource | `products://catalog` | Access product catalog |
| Prompt | `product_recommendation` | Generate product recommendation prompts |

The MCP server is available through the application's `/mcp` endpoint. The project also provides an STDIO entry point.

## System Architecture

The following diagram illustrates the architecture of the AI Sales Agent,
including FastAPI, PostgreSQL, Gemini, RAG, and MCP integration.

[Architecture diagram](docs/architecture.md)

## Future Improvements

- Expanded integration and end-to-end testing.
- Production deployment and monitoring.
- Improved observability and error tracking.
- Additional AI sales workflows.

## Author

**Jahanara Akter**

GitHub: [jahan257-create](https://github.com/jahan257-create)

---

**Note:** This project is developed as an AI engineering portfolio project.