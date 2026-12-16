# AI Data Assistant

An AI-powered business data assistant that combines
**Retrieval-Augmented Generation (RAG)** and **Text-to-SQL** to answer
questions about business policies and structured business data using
natural language.

The application intelligently routes questions to the appropriate
information source:

-   **RAG:** Answers questions using business documentation.
-   **SQL:** Converts natural-language questions into SQL queries and
    retrieves results from a SQLite database.
-   **BOTH:** Combines document-based answers with database analytics.

## Features

-   Natural-language business question answering.
-   Intelligent routing between RAG, SQL and combined workflows.
-   Document retrieval using ChromaDB vector search.
-   AI-powered SQL generation using OpenAI.
-   SQL validation using SQLGlot.
-   Read-only SQLite query execution.
-   Business analytics, including revenue, customer spending and order
    statistics.
-   Generated SQL visibility alongside query results.
-   Source references for document-based answers.
-   Chat interface built with React.
-   Docker Compose support for local deployment.
-   Persistent SQLite and ChromaDB data.

## Architecture

``` text
                  User
                   |
                   v
          React Frontend
                   |
                   v
             Nginx Proxy
                   |
                   v
             FastAPI Backend
                   |
                   v
             Query Router
                   |
          +--------+--------+
          |        |        |
          v        v        v
         RAG       SQL     BOTH
          |        |        |
          v        v        v
       ChromaDB  OpenAI   Combined
       + Docs    Text-to-  Response
                 SQL
                   |
                   v
              SQLite DB
```

## Technology Stack

  Component             Technology
  --------------------- -----------------------------
  Frontend              React 19
  Build Tool            Vite
  Web Server / Proxy    Nginx
  Backend               Python 3.12, FastAPI
  AI Integration        OpenAI API
  LLM Framework         LangChain, LangChain OpenAI
  Vector Database       ChromaDB
  Relational Database   SQLite
  SQL Validation        SQLGlot
  Containerization      Docker, Docker Compose

## Project Structure

``` text
ai-data-assistant/
│
├── backend/
│   ├── app/
│   │   ├── api/
│   │   ├── core/
│   │   ├── models/
│   │   └── services/
│   │       ├── assistant_service.py
│   │       ├── query_router.py
│   │       ├── rag_service.py
│   │       ├── sql_service.py
│   │       └── text_to_sql_service.py
│   │
│   ├── data/
│   │   ├── documents/
│   │   ├── chroma_db/
│   │   └── business.db
│   │
│   ├── scripts/
│   ├── Dockerfile
│   ├── .dockerignore
│   ├── requirements.txt
│   └── .env
│
├── frontend/
│   ├── src/
│   ├── Dockerfile
│   ├── nginx.conf
│   └── package.json
│
├── docker-compose.yml
└── README.md
```

## How It Works

### 1. Intelligent Query Routing

The application uses an LLM-based query router to classify incoming
questions into three categories:

-   **RAG:** Questions about business documentation and policies.
-   **SQL:** Questions requiring structured database information.
-   **BOTH:** Questions requiring both documentation and database
    results.

### 2. Retrieval-Augmented Generation (RAG)

The RAG workflow:

1.  Loads business documentation in Markdown format.
2.  Splits documents into smaller chunks.
3.  Generates embeddings using OpenAI.
4.  Stores document embeddings in ChromaDB.
5.  Retrieves relevant chunks based on the user's question.
6.  Uses an LLM to generate an answer grounded in the retrieved content.

### 3. Natural Language to SQL

The SQL workflow:

1.  Receives a natural-language business question.
2.  Uses an LLM to generate a SQLite SELECT query.
3.  Validates the generated SQL using SQLGlot.
4.  Executes the query using a read-only SQLite connection.
5.  Returns the results and generated SQL to the frontend.

The SQL execution layer restricts queries to approved tables and blocks
write operations.

### 4. Combined RAG + SQL

For questions involving both business policies and structured data, the
application retrieves relevant documentation and executes the required
SQL query, then combines the results into one response.

## Example Questions

### RAG Questions

-   What is our order cancellation policy?
-   How does the business calculate completed sales revenue?

### SQL Questions

-   Which product generated the highest revenue?
-   Which customer spent the most?
-   How many orders are pending?
-   Which products have less than 10 units in stock?
-   What is the average completed order value?

### Combined Questions

-   What is our cancellation policy and how many pending orders do we
    have?

## Running Locally with Docker

### Prerequisites

-   Docker Desktop
-   Docker Compose
-   OpenAI API key

### 1. Clone the repository

``` bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd ai-data-assistant
```

### 2. Configure environment variables

Create `backend/.env`:

``` env
OPENAI_API_KEY=your_openai_api_key
```

Keep your actual API key private. Never commit `.env` to GitHub.

### 3. Build and start the application

``` bash
docker compose up -d --build
```

### 4. Open the application

Frontend:

http://localhost:3000

Backend health endpoint:

http://localhost:3000/api/health

### 5. View container status

``` bash
docker compose ps
```

### 6. View application logs

``` bash
docker compose logs -f
```

### 7. Stop the application

``` bash
docker compose down
```

SQLite, ChromaDB and business documents are stored in the mounted
`backend/data` directory and persist when containers are stopped or
recreated.

## Running Without Docker (Development)

### Backend

``` bash
cd backend

python -m venv .venv
source .venv/bin/activate

pip install -r requirements.txt

uvicorn app.main:app --reload
```

Backend API:

http://localhost:8000

Swagger documentation:

http://localhost:8000/docs

### Frontend

Open another terminal:

``` bash
cd frontend

npm install
npm run dev
```

Frontend:

http://localhost:5173

## Security Considerations

-   API credentials are supplied through environment variables.
-   `.env` and local data are excluded from Docker build contexts.
-   SQL generation is restricted to SELECT queries.
-   SQLGlot validates generated SQL.
-   SQLite connections use read-only mode for generated queries.
-   Database access is restricted to approved tables.

These safeguards reduce the risk of unsafe generated queries; they do
not replace a comprehensive production security review.

## Future Enhancements

-   PostgreSQL integration.
-   Authentication and role-based access control.
-   Support for uploading business documents.
-   More advanced business analytics.
-   Automated testing and CI/CD.
-   Improved observability and structured logging.
-   Production-grade deployment configuration.

## Project Goal

This project demonstrates how Generative AI can be integrated with
traditional backend systems to build an intelligent business assistant
that understands natural-language questions, retrieves information from
documents and performs structured database analytics.

It combines practical backend development, LLM integration, RAG,
Text-to-SQL, database security and containerization in one application.
