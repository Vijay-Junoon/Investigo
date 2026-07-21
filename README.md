# Investigo: Multi-Agent AI Research System

**Investigo** is an autonomous, multi-agent AI research platform designed to automate deep information gathering, synthesis, and publication-grade report compilation. Given a single research query, Investigo decomposes the topic into distinct sub-topics, conducts parallel web searches, normalizes findings using distributed LLM agents, and compiles a comprehensive, academic-grade Markdown and PDF research dossier.

---

## 🚀 Phase One: Core Multi-Agent Pipeline & Dashboard
**Status:** Completed  
**Completion Date:** July 10, 2026  
Introduced the core multi-agent orchestrator, plan-search-synthesis pipeline, dark-mode SPA dashboard, and ReportLab PDF document compilation.

---

## ⚡ Phase Two: Caching, RAG Q&A, Presentation Generation, and Verification Lineage
**Status:** Completed  
**Completion Date:** July 15, 2026  
Introduced semantic optimizations, slides exports, interactive follow-ups, and academic validation metrics.

### Key Additions:
* **Intelligent Caching:** Implemented Redis-based query caching. Recurring research searches fetch compiled reports instantly from the cache, bypassing redundant network queries and API execution.
* **Vectorized Query Retrieval & RAG Agent:** Created a local vector store utilizing **Chroma** and **HuggingFace Embeddings (`BAAI/bge-base-en-v1.5`)**. Compiled dossiers are automatically chunked and vectorized, enabling a grounded RAG-driven Q&A assistant to answer context-aware follow-up queries.
* **Multi-Format Presentation Slides:** Integrated automatic generation of slide presentation dossiers. Supports download in both standard PowerPoint (`.pptx`) format (built with `python-pptx`) and clean interactive web slideshows (`.html`).
* **Live Research Statistics Panel:** Built a dedicated global statistics sidebar on the right side of the screen. Tracks:
  * **Sources:** Number of web-extracted references.
  * **Searches:** Number of planned search queries executed.
  * **Time:** A smooth, live-updating client-side elapsed timer synced with backend compilation benchmarks.
* **Interactive Evidence Graph:** Integrated a visual lineage tracer showing verification pathways:
  `Claim` $\rightarrow$ `Paper` $\rightarrow$ `Dataset` $\rightarrow$ `Author` $\rightarrow$ `Institution` $\rightarrow$ `Citation Count`.
  Features expandable node cards displaying research abstracts, publisher details, bio profiles, and impact metrics.

---

## 🎨 Phase Three: UI Revamp, User Account System, and Research History Project Workspace
**Status:** Completed  
**Completion Date:** July 21, 2026  
Introduced a full UI/UX revamp, secure user authentication system, and persistent multi-project research workspace.

### Key Additions:
* **UI/UX Revamp:** Re-engineered single-page application dashboard featuring modern typography (*Manrope*, *Inter*, *Geist Mono*), dynamic noise overlay texture, translucent glassmorphism panels (`backdrop-blur`), top-lit border treatments, vibrant Emerald/Teal status indicators, and responsive workspace layouts.
* **User Account & Auth System:** Implemented full user authentication backed by PostgreSQL and **SQLAlchemy ORM**. Features secure password hashing with `bcrypt` and HTTP-Only JWT session cookies (`access_token`, HS256 algorithm). Includes user registration, login, logout, and auth state persistence.
* **Research History & Project Workspace Concept:** Transformed single-session execution into a multi-project workspace architecture. Users maintain a personal research history drawer in the left navigation sidebar. Each project persists its full state—including query tasks, raw web evidence, normalized summaries, compiled markdown report, presentation slides, background execution logs, and elapsed time—as structured JSONB records.
* **Project-Grounded Vector RAG:** Upgraded vector retrieval in Chroma to support metadata filtering by `project_id`. Follow-up Q&A queries are strictly context-isolated to the active research project workspace.

---

## 📐 System Architecture

Below is the updated conceptual system architecture of the Investigo platform:

![Investigo System Architecture](architecture.png)

The system coordinates end-to-end execution across the following stages and components:

1. **Authentication Layer (`mail, pwd`):**
   * Handles user login and account creation via FastAPI JWT authentication (`access_token` cookie) backed by PostgreSQL & SQLAlchemy (`User` table).
2. **Project Workspace Selection (`History / New`):**
   * Users can select an existing project from their research history or initialize a new research project workspace (`Project` table).
3. **Query Ingestion & Caching Check (`Check Cache`):**
   * Evaluates incoming research queries against **Redis** (exact prompt matching) and **Chroma Vector DB** (semantic similarity matches).
   * **Cache Hit (Yes):** Directly routes cached dossiers to the **Format & Display** engine for immediate presentation.
   * **Cache Miss (No):** Hands off execution to the **Orchestrator**.
4. **Orchestrator & Distributed Agent Execution:**
   * **Planner Agent:** Decomposes the master research topic into discrete, targeted sub-tasks.
   * **Searcher Agent:** Executes parallel web searches using the **Tavily API** for each sub-task to retrieve raw evidence.
   * **Normalizer Agent:** Synthesizes raw text into structured summaries and key takeaways, returning normalized data to the orchestrator.
5. **Format, Display & Downstream Engines:**
   * **Store Cache:** Saves finalized research dossiers back to Redis and vector storage.
   * **Interactive Web Dashboard:** Renders formatted markdown reports, research stats, evidence graphs, and source citations.
   * **Follow-up Agent (RAG):** Answers context-grounded queries filtered by `project_id`.
   * **PDF / PPTX / HTML Presentation Engines:** Compiles downloadable publication-grade PDF documents, PowerPoint slides, and web presentations.

---

## 🛠️ Key Features (What Works)

Investigo is fully operational with the following core modules:

### 1. Modern UI Dashboard & Workspace Layout
* **True Void Dark Mode & Aesthetics:** Premium, responsive dashboard with a deep black theme (`#131313`), glassmorphism panels, top-lit border highlights, teal accent glows (`#10b981`), and custom micro-animations (e.g., active agent pulsing, live research progress).
* **Research History Workspace (Left Navigation Drawer):** Interactive drawer listing all past research projects for the logged-in user, complete with real-time status badges, search query summaries, timestamp sorting, and one-click workspace switching.
* **Research Stats Panel (Right Sidebar):** Tracks active session metrics: Sources count, Searches count, and a real-time ticking elapsed timer synced with project execution state.
* **In-Browser Markdown Renderer:** Dynamically parses and renders the compiled markdown dossier utilizing `marked.min.js` with bespoke styling for headings, lists, links, blockquotes, and tables.
* **Evidence Graph Tab:** Renders expandable cascading cards tracing claim lineages from claims down to databases, research authors, universities, and citation statistics.
* **Sources & Citations Tab:** Displays a clean list of all gathered web references with title links, URLs, and custom relevance scores.
* **Interactive Q&A Panel:** An in-app chat interface grounded in the active project's Chroma vector database.

### 2. Multi-Agent Pipeline Engine & Persistence
Orchestrates a robust 5-phase execution flow running asynchronously in the background with PostgreSQL database state synchronization:
* **Phase 1: Planning Agent ([planner.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/planner.py))**
  * Uses **Groq's Llama 3.3-70B** to break down research queries into 8 to 20 distinct, non-overlapping sub-topics suited for web queries.
* **Phase 2: Search Agent ([searcher.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/searcher.py))**
  * Spawns multi-threaded network workers (`ThreadPoolExecutor`) querying the **Tavily Search API** in parallel.
  * Filters out low-confidence search results using a custom relevance threshold (score > 0.70).
* **Phase 3: Normalizer Agent ([normalizer.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/normalizer.py))**
  * Synthesizes raw page text into structured summaries (60–120 words) and key takeaways (3–6 bullet points).
  * Executes normalization tasks in parallel and implements **API Key Rotation** (up to 5 rotating keys) to circumvent Groq rate limits.
* **Phase 4: Compiler Agent ([compiler.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/compiler.py))**
  * Integrates the normalized summaries, key points, and verified source citations into a unified, academic-grade research paper.
* **Phase 5: Document & Slides Generation Engines**
  * **PDF Engine ([pdf_generator.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/pdf_generator.py)):** Leverages **ReportLab** to generate styled, print-ready PDF reports with headers, footers, cover pages, and shaded citation tables.
  * **PowerPoint Engine ([pptx_generator.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/pptx_generator.py)):** Generates structured `.pptx` slides containing titles, speaker notes, and bullet summaries.
  * **HTML Presentation Engine ([html_presentation_generator.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/html_presentation_generator.py)):** Generates clean interactive slide templates.

---

## 📂 Codebase Architecture

```directory
Research Agent/
├── main.py                   # Server entrypoint (Uvicorn launcher)
├── requirements.txt           # Dependency specifications
├── evidence.json              # Cached web evidence database for demo queries
├── cache/
│   └── redis.py              # Redis client caching wrapper
├── models/
│   ├── __init__.py
│   └── state.py              # Pydantic schemas (State, Evidence, NormalizedEvidence, Slide)
├── notebooks/
│   └── workspace.ipynb       # Jupyter notebook workspace
├── src/
│   ├── db.py                 # SQLAlchemy ORM schemas (User, Project) & bcrypt password hashing
│   ├── index.html            # Frontend SPA Web Dashboard with Auth & History Drawer
│   ├── pdf_generator.py      # Custom ReportLab PDF styling engine
│   ├── pptx_generator.py     # python-pptx PowerPoint compiler
│   ├── html_presentation_generator.py # HTML slides compiler
│   ├── server.py             # FastAPI App, JWT Auth middleware, Project Workspace APIs & Background Pipeline
│   └── agents/
│       ├── __init__.py
│       ├── planner.py        # Planning agent logic (Groq / Llama-3.3-70B)
│       ├── searcher.py       # Parallel searcher using Tavily API
│       ├── normalizer.py     # Content synthesis agents with key rotation
│       ├── compiler.py       # Master synthesis and compiling agent
│       ├── rag.py            # RAG Q&A engine with per-project vector filtering
│       ├── vector_db.py      # Chroma Vector DB setup & embeddings loader
│       └── presentation_generator.py # Presentation outlines generator agent
```

---

## 🔌 API Documentation

FastAPI exposes the following RESTful interface:

### User Authentication Endpoints
* **`POST /api/auth/register`**
  * Registers a new user account.
  * **Payload:** `{"email": "<email>", "password": "<password>"}`
* **`POST /api/auth/login`**
  * Authenticates user and sets HTTP-Only JWT `access_token` cookie.
  * **Payload:** `{"email": "<email>", "password": "<password>"}`
* **`POST /api/auth/logout`**
  * Clears authentication session cookie.
* **`GET /api/auth/me`**
  * Returns active user profile information (`id`, `email`).

### Project Workspace & Research Endpoints
* **`GET /api/projects`**
  * Lists all research projects belonging to the authenticated user, ordered by creation timestamp.
* **`GET /api/projects/{project_id}`**
  * Retrieves complete project workspace details (tasks, evidence, normalized content, report, presentation slides, execution logs).
* **`GET /api/projects/{project_id}/status`**
  * Retrieves real-time pipeline status, progress percentage, log streams, and elapsed time for a specific project.
* **`POST /api/research`**
  * Initiates a background research process tied to a new project instance for the logged-in user.
  * **Payload:** `{"query": "<search_query>"}`
* **`POST /api/follow-up`**
  * Submits follow-up questions to the grounded RAG assistant for a target project.
  * **Payload:** `{"project_id": <int>, "question": "<question>"}`
* **`GET /api/download-pdf?project_id=<id>`**
  * Serves the generated PDF file stream for the specified project.
* **`GET /api/download-pptx?project_id=<id>`**
  * Serves the generated PowerPoint `.pptx` presentation for the specified project.
* **`GET /api/download-html-presentation?project_id=<id>`**
  * Serves the generated HTML slide deck for the specified project.
* **`GET /`**
  * Serves the frontend single-page web dashboard.

---

## ⚙️ Setup and Installation

### 1. Prerequisites
* Python 3.10 or higher.
* An active internet connection.
* PostgreSQL database instance running locally or hosted remotely.
* Redis server (running locally for caching).

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory and populate it with your configuration and API credentials:
```env
# Database Connection (PostgreSQL)
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/investigo

# JWT Authentication Secret Key
JWT_SECRET=your_secure_jwt_secret_key_here

# Groq API Key for RAG Agent
RAG_AGENT_KEY=gsk_your-api-key-here

# Tavily API Key for Searcher Agent
TAVILY_API_KEY=tvly-your-api-key-here

# Main Groq API Key for Planner & Compiler
GROQ_API_KEY=gsk_your-api-key-here

# Optional: Rotating keys for Normalizer agents to scale concurrent traffic
NORMALIZER_ONE=gsk_...
NORMALIZER_TWO=gsk_...
NORMALIZER_THREE=gsk_...
NORMALIZER_FOUR=gsk_...
NORMALIZER_FIVE=gsk_...
```

### 4. Run the Server
Launch the application by running:
```bash
python main.py
```
The server launches at `http://localhost:8000`. Navigate to this URL in your web browser to sign up, log in, and manage your research workspace.

