# AI-Powered Enterprise Knowledge & Data Assistant

An AI-powered enterprise assistant that brings company handbook knowledge, employee records, and business analytics into one conversational workspace. Users can ask natural-language questions about company policies, employee information, attendance, salaries, departments, and workforce analytics.

The application combines Retrieval-Augmented Generation (RAG), large language models, hybrid document retrieval, MCP-based database tools, and a Streamlit interface.

> **Project status:** Functional end-to-end capstone implementation. The included evaluation report records **32/32 passing tests (100%)** for the project's predefined evaluation suite. This is a test pass rate, not a claim of 100% factual accuracy for all possible questions.

---

## Contents

- [Overview](#overview)
- [Key features](#key-features)
- [System architecture](#system-architecture)
- [Technology stack](#technology-stack)
- [Project structure](#project-structure)
- [Prerequisites](#prerequisites)
- [Installation and setup](#installation-and-setup)
- [Running the application](#running-the-application)
- [Document ingestion](#document-ingestion)
- [Running the evaluation suite](#running-the-evaluation-suite)
- [Evaluation results](#evaluation-results)
- [Screenshots](#screenshots)
- [Example questions](#example-questions)
- [Implementation notes and limitations](#implementation-notes-and-limitations)

---

## Overview

Enterprise teams often need to consult multiple sources to answer everyday questions: policy documents, employee databases, and business reports. This project demonstrates how these sources can be made accessible through a single natural-language interface.

The assistant routes incoming questions to one or both of two information paths:

1. **Document knowledge (RAG):** Retrieves relevant passages from an employee handbook and generates an answer grounded in the retrieved context, with source and page citations.
2. **Structured company data:** Uses MCP tools to query employee, department, salary, and attendance information stored in SQLite and analytics models in DuckDB/dbt.

A Streamlit application provides the chat experience and a separate analytics dashboard.

---

## Key features

### 1. Retrieval-Augmented Generation

- Extracts text from PDF employee-handbook documents using `pypdf`.
- Splits content into section-aware, overlapping text chunks.
- Generates embeddings using Ollama's `nomic-embed-text` model.
- Stores document chunks and metadata in persistent ChromaDB.
- Retrieves candidates using semantic vector search and BM25 keyword search.
- Combines retrieval rankings using Reciprocal Rank Fusion (RRF).
- Reranks candidate passages using a Sentence Transformers CrossEncoder.
- Generates answers using the retrieved handbook context and includes source/page citations.

### 2. LLM integration

- Supports local inference through Ollama using Qwen 2.5 3B.
- Supports Google Gemini through the Google GenAI SDK.
- Selects the configured provider using environment variables.
- Uses an LLM-assisted fallback for query classification when deterministic routing patterns do not match.

### 3. Intelligent query routing

The assistant classifies questions into three categories:

- **RAG:** Questions about handbook policies and workplace procedures.
- **DATABASE:** Questions about employee records, salary, attendance, departments, or analytics.
- **BOTH:** Questions that require both handbook information and structured company data.

For combined questions, the assistant obtains the document-based and database-based answers separately and presents them together.

### 4. MCP-based database tools

A dedicated Model Context Protocol (MCP) server exposes 11 tools for structured company data operations:

- Employee count
- Highest-paid employee
- Department salary summary
- Employee attendance by name and date
- Employee salary history
- Department salary analysis
- Employee department summary
- Daily attendance summary
- Total salary expenditure
- Current employee salary
- Departments by location

The database assistant connects to the MCP server over standard input/output (stdio) and uses Ollama tool calling to select and execute database tools.

### 5. Analytics with dbt and DuckDB

- Loads company tables from SQLite into DuckDB.
- Uses dbt staging models to prepare source tables.
- Builds mart models for department salary analysis, employee/department summaries, and daily attendance summaries.
- Displays workforce, salary, department, and attendance metrics in the Streamlit dashboard.

### 6. Interactive Streamlit application

- Conversational interface for handbook and database questions.
- Suggested questions and conversation controls.
- Separate analytics dashboard.
- KPI cards, charts, and department-level data tables.

---

## System architecture

```mermaid
flowchart TD
    U[User] --> UI[Streamlit Application]
    UI --> ROUTER[Question Classification and Routing]

    ROUTER -->|RAG| RAG[RAG Pipeline]
    ROUTER -->|DATABASE| DBASSIST[Database Assistant]
    ROUTER -->|BOTH| COMBINE[Combined Answer Orchestration]

    RAG --> PDF[PDF Handbook]
    PDF --> LOAD[PDF Extraction and Section-Aware Chunking]
    LOAD --> EMB[Ollama nomic-embed-text]
    EMB --> CHROMA[(ChromaDB)]

    RAG --> VSEARCH[Semantic Vector Search]
    RAG --> BM25[BM25 Keyword Search]
    CHROMA --> VSEARCH
    VSEARCH --> RRF[Reciprocal Rank Fusion]
    BM25 --> RRF
    RRF --> RERANK[CrossEncoder Reranking]
    RERANK --> LLM[Configured Answer LLM]
    LLM --> RAGANSWER[Grounded Answer with Citations]

    DBASSIST --> MCPCLIENT[MCP Client]
    MCPCLIENT <-->|stdio| MCPSERVER[MCP Database Server]
    MCPSERVER --> TOOLS[11 Database Tools]
    TOOLS --> SQLITE[(SQLite Company Database)]

    SQLITE --> LOADDUCK[Load Company Data]
    LOADDUCK --> DUCK[(DuckDB)]
    DUCK --> DBT[dbt Staging and Mart Models]
    DBT --> ANALYTICS[Analytics Data]

    COMBINE --> RAGANSWER
    COMBINE --> DBASSIST
    RAGANSWER --> RESPONSE[Final Assistant Response]
    DBASSIST --> RESPONSE
    RESPONSE --> UI

    ANALYTICS --> DASH[Streamlit Analytics Dashboard]
    DASH --> UI
```

### RAG retrieval flow

1. Identify the relevant handbook section.
2. Expand the query and retrieve semantically similar chunks from ChromaDB.
3. Retrieve keyword-matched chunks using BM25.
4. Merge ranked results using Reciprocal Rank Fusion.
5. Rerank the candidates using a CrossEncoder.
6. Build a context containing source, page, and section metadata.
7. Generate a concise answer using the configured LLM and the retrieved context.

---

## Technology stack

| Area | Technologies |
|---|---|
| Programming | Python, SQL |
| Frontend | Streamlit |
| LLMs | Ollama, Qwen 2.5 3B, Google Gemini |
| Embeddings | Ollama `nomic-embed-text` |
| Vector database | ChromaDB |
| Retrieval | Semantic vector search, BM25, Reciprocal Rank Fusion |
| Reranking | Sentence Transformers CrossEncoder |
| AI tool integration | Model Context Protocol (MCP) |
| Operational database | SQLite |
| Analytics database | DuckDB |
| Data transformation | dbt |
| PDF processing | pypdf |
| Data handling | pandas |
| Configuration | python-dotenv |

---

## Project structure

```text
enterprise_assistant/
│
├── backend/
│   ├── assistant.py                 # Main question router and orchestration
│   ├── database_assistant.py        # MCP client and database tool calling
│   └── llm_client.py                # Ollama / Gemini provider interface
│
├── config/
│   └── settings.py                  # Application and model configuration
│
├── data/
│   └── documents/                   # Source PDF handbook documents
│
├── database/
│   ├── company.db                   # Generated locally; excluded from Git
│   ├── create_database.py
│   ├── seed_database.py
│   ├── db_tools.py
│   ├── dbt_tools.py
│   └── enterprise_analytics.duckdb  # Generated locally; excluded from Git
│
├── enterprise_analytics/
│   ├── dbt_project.yml
│   ├── load_company_data.py
│   └── models/
│       ├── staging/                 # dbt staging models
│       └── marts/                   # dbt analytics models
│
├── frontend/
│   ├── app.py                       # Main Streamlit chat application
│   └── pages/
│       └── 1_Analytics_Dashboard.py # Analytics dashboard
│
├── mcp_servers/
│   └── database_mcp_server.py       # MCP server exposing 11 tools
│
├── rag/
│   ├── document_loader.py           # PDF extraction and chunking
│   ├── ingest.py                    # Document ingestion entry point
│   ├── vector_store.py              # ChromaDB and embeddings
│   ├── search.py                    # Semantic search and query expansion
│   ├── bm25_search.py               # BM25 keyword retrieval
│   ├── hybrid_search.py              # Hybrid retrieval and RRF
│   ├── reranker.py                  # CrossEncoder reranking
│   ├── section_router.py            # Handbook section identification
│   └── answer_generator.py          # Grounded RAG answer generation
│
├── tests/
│   ├── evaluation_cases.py          # 32 predefined evaluation cases
│   ├── evaluate_assistant.py        # Evaluation runner
│   └── evaluation_results.csv       # Recorded evaluation output
│
├── requirements.txt
└── README.md
```

---

## Prerequisites

The project was developed and tested in a Windows environment.

Install the following before setup:

- Python 3.14 (the development environment used Python 3.14.10).
- Git (optional, for cloning and version control).
- Ollama for local LLM inference and embedding generation.
- A Google Gemini API key if using Gemini as the answer-generation provider.

Download Ollama from [https://ollama.com/download](https://ollama.com/download).

Pull the required local models:

```powershell
ollama pull qwen2.5:3b
ollama pull nomic-embed-text
```

Ensure Ollama is running before starting the application.

---

## Installation and setup

### 1. Clone the repository

```powershell
git clone <YOUR_REPOSITORY_URL>
cd enterprise_assistant
```

If you are using the project ZIP rather than Git, extract it and open the `enterprise_assistant` folder in VS Code.

### 2. Create and activate a virtual environment

```powershell
py -3.14 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

If PowerShell blocks activation, you can use the environment's Python executable directly:

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
```

### 3. Install Python dependencies

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root. Do not commit this file or publish API keys.

For local Ollama inference:

```env
LLM_PROVIDER=ollama
OLLAMA_MODEL=qwen2.5:3b
GEMINI_MODEL=gemini-3.5-flash-lite
```

For Gemini answer generation:

```env
LLM_PROVIDER=gemini
GEMINI_API_KEY=your_gemini_api_key
GEMINI_MODEL=gemini-3.5-flash-lite
OLLAMA_MODEL=qwen2.5:3b
```

The database MCP tool-calling component currently uses Ollama and `OLLAMA_MODEL` for tool selection, even when Gemini is configured as the main answer-generation provider.

### 5. Prepare the company database

The project ZIP may include an existing SQLite database. If you need to recreate and seed it, run:

```powershell
python database/create_database.py
python database/seed_database.py
```

Only do this if you intend to recreate the local sample database; these scripts may replace or repopulate existing data.

### 6. Ingest the handbook documents

Place PDF files in:

```text
data/documents/
```

Then run:

```powershell
python -m rag.ingest
```

The ingestion process extracts PDF pages, creates section-aware chunks, generates embeddings, and stores them in the persistent ChromaDB collection.

### 7. Prepare analytics data

Load the SQLite company tables into DuckDB:

```powershell
python enterprise_analytics/load_company_data.py
```

Run dbt from the analytics project directory:

```powershell
cd enterprise_analytics
dbt run
```

Return to the project root:

```powershell
cd ..
```

The dbt DuckDB profile must be configured in your local dbt profiles directory (`%USERPROFILE%\.dbt\profiles.yml`) with the `enterprise_analytics` profile and a DuckDB path pointing to the project's `database/enterprise_analytics.duckdb` file. Keep local profile configuration out of version control.

---

## Running the application

From the project root, activate the virtual environment and start Ollama. Then run:

```powershell
streamlit run frontend/app.py
```

Open the local URL printed by Streamlit, normally:

```text
http://localhost:8501
```

The analytics dashboard is available through the Streamlit multipage navigation.

---

## Running the evaluation suite

From the project root:

```powershell
python tests/evaluate_assistant.py
```

The evaluation suite contains 32 predefined cases across five groups:

| Test group | Coverage | Cases |
|---|---|---:|
| RAG | Employee handbook and policy questions | 8 |
| DB | Employee and operational database questions | 9 |
| DBT | Analytics and transformed data questions | 7 |
| BOTH | Questions requiring handbook and database information | 6 |
| EDGE | Edge-case questions | 2 |
| **Total** | | **32** |

The runner checks predicted question category, required answer terms, approved alternative terms, and forbidden terms, and records response time. Results are written to:

```text
tests/evaluation_results.csv
```

---

## Evaluation results

The latest recorded evaluation completed with the following result:

| Metric | Result |
|---|---:|
| Total test cases | 32 |
| Passed | 32 |
| Failed | 0 |
| Errors | 0 |
| Pass rate | **100.00%** |
| Average response time | **4.80 seconds** |

### Results by category

| Category | Passed | Pass rate |
|---|---:|---:|
| RAG | 8/8 | 100% |
| DB | 9/9 | 100% |
| DBT | 7/7 | 100% |
| BOTH | 6/6 | 100% |
| EDGE | 2/2 | 100% |

**Evaluation note:** The 100% figure represents the pass rate on this project's 32 predefined test cases and keyword/category-based checks. It should not be interpreted as a guarantee of universal answer accuracy. Manual factual-grounding review is also recommended when changing the handbook, retrieval pipeline, prompts, models, or database.

---

## Screenshots

The screenshots below show the Streamlit chat interface, grounded handbook answers, database-backed analytics responses, and the standalone analytics dashboard.

### Chat interface

![Enterprise assistant chat interface](docs/images/chat-home.PNG)

### RAG response with handbook citations

![RAG answer with source citations](docs/images/rag-answer.png.PNG)

### Database analytics response with chart

![Department salary distribution response](docs/images/database-answer.png.PNG)

### Analytics dashboard

![Enterprise analytics dashboard](docs/images/analytics-dashboard.PNG)

---

## Example questions

### Handbook / RAG

- What is the company's attendance policy?
- How should employees report workplace harassment?
- How should employees protect confidential company information?
- What should an employee do if they suspect workplace violence?

### Employee database

- Who is the highest-paid employee?
- What is Arun's current salary?
- Was Priya absent on 14 December 2026?
- How many employees work in the company?

### Business analytics

- Which department has the highest average salary?
- What is the total salary expenditure?
- Give me the attendance summary showing present, absent, and late employees.
- How many employees are there in each department?

### Combined questions

- What is the attendance policy, and was Priya absent on 14 December 2026?
- What should employees do if they suspect workplace violence, and how many employees work in the company?

---

## Implementation notes and limitations

- The application uses a sample employee handbook and synthetic company data for demonstration. Replace these with authorized, organization-approved sources before any real deployment.
- The handbook supplied with the project contains bracketed template provisions. Confirm and customize these provisions before treating the handbook as an organization's adopted policy.
- The application is a capstone/demo implementation, not a production-ready HR system. It does not provide enterprise authentication, role-based access control, or production security controls.
- Gemini is used for the configured main LLM response path when selected. Database MCP tool selection currently remains Ollama-based.
- The evaluation suite is a useful regression check, but its predefined tests do not cover every possible question or establish universal factual correctness.

---

## Future improvements

- Improve handling of bracketed handbook template content and policy status.
- Expand evaluation with semantic answer-quality, citation-accuracy, and retrieval-relevance metrics.
- Add authentication and role-based access controls before using real employee data.
- Add structured logging, monitoring, and error handling for production operation.
- Deploy the application with secure configuration and managed data services.

---

## License

Add a license file and update this section if you intend to publish the repository publicly. Ensure that you have permission to distribute any handbook, sample data, and other included assets.
