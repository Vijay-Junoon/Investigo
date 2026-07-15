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

## 📐 System Architecture

Below is the conceptual architecture of the Investigo multi-agent pipeline:

![Investigo System Architecture](architecture.png)

The system coordinates information flow between dedicated agent components:
* **Plan Agent (Agent 1):** Accepts the research query and breaks it down into granular sub-tasks.
* **Search Agent (Agent 2):** Performs parallel web searches for each sub-task to retrieve raw text evidence.
* **Normalizer Agent (Agent 3):** Normalizes and synthesizes the raw evidence into structured summaries and key takeaways, returning them to the orchestrator.
* **Q&A & Presentation Agents (Agent 4):** Vectorizes final reports for context-aware Q&A and designs presentation layouts.

---

## 🛠️ Key Features (What Works)

Investigo is fully operational with the following core modules:

### 1. UI Dashboard & Sidebar Elements
* **True Void Dark Mode:** Premium, responsive dashboard with a deep black theme (`#0A0A0A`), glassmorphism panels, teal accent glows (`#2dd4bf`), and custom micro-animations (e.g., active agent pulsing).
* **Research Stats Panel (Right Sidebar):** Tracks active session metrics: Sources count, Searches count, and a real-time ticking elapsed timer.
* **In-Browser Markdown Renderer:** Dynamically parses and renders the compiled markdown dossier utilizing `marked.min.js` with bespoke styling for headings, lists, links, blockquotes, and tables.
* **Evidence Graph Tab:** Renders expandable cascading cards tracing claim lineages from claims down to databases, research authors, universities, and citation statistics.
* **Sources & Citations Tab:** Displays a clean list of all gathered web references with title links, URLs, and custom relevance scores.
* **Interactive Q&A Panel:** An in-app chat interface grounded in the report's Chroma vector database.

### 2. Multi-Agent Pipeline Engine 
Orchestrates a robust 5-phase execution flow running asynchronously in the background:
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
│   ├── index.html            # Frontend SPA Web Dashboard
│   ├── pdf_generator.py      # Custom ReportLab PDF styling engine
│   ├── pptx_generator.py     # python-pptx PowerPoint compiler
│   ├── html_presentation_generator.py # HTML slides compiler
│   ├── server.py             # FastAPI App, REST endpoints, and pipeline execution
│   └── agents/
│       ├── __init__.py
│       ├── planner.py        # Planning agent logic (Groq / Llama-3.3-70B)
│       ├── searcher.py       # Parallel searcher using Tavily API
│       ├── normalizer.py     # Content synthesis agents with key rotation
│       ├── compiler.py       # Master synthesis and compiling agent
│       ├── rag.py            # RAG question answering engine
│       ├── vector_db.py      # Chroma Vector DB setup & embeddings loader
│       └── presentation_generator.py # Presentation outlines generator agent
```

---

## 🔌 API Documentation

FastAPI exposes the following RESTful interface:

* **`POST /api/research`**
  * Initiates a background research process.
  * **Payload:** `{"query": "<search_query>"}`
* **`GET /api/status`**
  * Retrieves real-time pipeline status, progress percentage, log streams, sub-tasks, and elapsed time.
* **`GET /api/report`**
  * Retrieves the synthesized report, evidence sets, and interactive evidence graph metrics.
* **`POST /api/follow-up`**
  * Submits follow-up questions to the grounded RAG assistant.
  * **Payload:** `{"question": "<question>"}`
* **`GET /api/download-pdf`**
  * Serves the generated PDF file stream.
* **`GET /api/download-pptx`**
  * Serves the generated PowerPoint `.pptx` presentation.
* **`GET /api/download-html-presentation`**
  * Serves the generated HTML slide deck.
* **`GET /`**
  * Serves the frontend single-page web dashboard.

---

## ⚙️ Setup and Installation

### 1. Prerequisites
* Python 3.10 or higher.
* An active internet connection.
* Redis server (running locally for caching).

### 2. Install Dependencies
```bash
pip install -r requirements.txt
```

### 3. Environment Configuration
Create a `.env` file in the root directory and populate it with your API credentials:
```env
# Tavily API Key for Searcher
TAVILY_API_KEY=tvly-your-api-key-here

# Main Groq API Key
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
The server launches at `http://localhost:8000`. Navigate to this URL in your web browser to interact with the dashboard.
