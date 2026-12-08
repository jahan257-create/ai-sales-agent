
# AI Sales Agent - System Architecture

This diagram shows the main components and how they interact.

```mermaid
flowchart TB
    CLIENT["Client (Admin / Customer)"]

    subgraph API["FastAPI Application"]
        MAIN["main.py"]
        AUTH_R["Authentication Router"]
        PRODUCT_R["Product Router"]
        CHAT_R["Chat Router"]
        CONV_R["Conversation Router"]
    end

    subgraph SERVICES["Service Layer"]
        AUTH_S["Auth Service"]
        PRODUCT_S["Product Service"]
        CHAT_S["Chat Service"]
        CONV_S["Conversation Service"]
        RAG_S["RAG Service"]
    end

    subgraph DATABASE["Database Layer"]
        DB[("PostgreSQL + pgvector")]
    end

    subgraph AI["AI Integration"]
        GEMINI["Google Gemini API"]
        EMBEDDING["Gemini Embedding Provider"]
    end

    subgraph MCP["MCP Capabilities"]
        TOOLS["search_products / check_product_availability"]
        RESOURCE["products://catalog"]
        PROMPT["product_recommendation"]
    end

    CLIENT --> MAIN
    MAIN --> AUTH_R
    MAIN --> PRODUCT_R
    MAIN --> CHAT_R
    MAIN --> CONV_R

    AUTH_R --> AUTH_S
    PRODUCT_R --> PRODUCT_S
    CHAT_R --> CHAT_S
    CONV_R --> CONV_S

    AUTH_S --> DB
    PRODUCT_S --> DB
    CONV_S --> DB

    CHAT_S --> PRODUCT_S
    CHAT_S --> RAG_S
    CHAT_S --> GEMINI
    RAG_S --> EMBEDDING
    EMBEDDING --> GEMINI
    RAG_S --> DB

    MAIN --> TOOLS
    TOOLS --> PRODUCT_S
    RESOURCE --> PRODUCT_S
```
S