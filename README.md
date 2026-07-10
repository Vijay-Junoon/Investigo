# Investigo: Multi-Agent AI Research System

**Investigo** is an autonomous, multi-agent AI research platform designed to automate deep information gathering, synthesis, and publication-grade report compilation. Given a single research query, Investigo decomposes the topic into distinct sub-topics, conducts parallel web searches, normalizes findings using distributed LLM agents, and compiles a comprehensive, academic-grade Markdown and PDF research dossier.

## 🚀 Phase One: Core Multi-Agent Pipeline & Dashboard
**Status:** Completed  
**Completion Date:** July 10, 2026  
**Target Release:** GitHub (Phase One Production-Ready)

---

## 📐 System Architecture

Below is the conceptual architecture of the Investigo multi-agent pipeline:

![Investigo System Architecture](architecture.png)

The system utilizes a centralized orchestrator to coordinate information flow between dedicated agent components:
* **Plan Agent (Agent 1):** Accepts the research query and breaks it down into granular sub-tasks.
* **Search Agent (Agent 2):** Performs parallel web searches for each sub-task to retrieve raw text evidence.
* **Normalizer Agent (Agent 3):** Normalizes and synthesizes the raw evidence into structured summaries and key takeaways, returning them to the orchestrator to generate the final display content and PDF report.

---

## 🛠️ Key Features (What Works)

Investigo is fully operational with the following core modules:

### 1. Modern Glassmorphic UI Dashboard (`src/index.html`)
* **True Void Dark Mode:** Premium, responsive dashboard with a deep black theme (`#0A0A0A`), glassmorphism panels, teal accent glows (`#2dd4bf`), and custom micro-animations (e.g., active agent pulsing).
* **Real-Time Progress Tracking:** Live status indicators, a smooth progress bar (0% to 100%), and an interactive console streaming execution log timestamps.
* **In-Browser Markdown Renderer:** Dynamically parses and renders the compiled markdown dossier utilizing `marked.min.js` with bespoke styling for headings, lists, links, blockquotes, and tables.
* **Sources & Citations Tab:** Displays a clean list of all gathered web references with title links, URLs, and custom relevance scores.
* **One-Click PDF Download:** Immediate access to download the final formatted PDF document directly from the dashboard.

### 2. Multi-Agent Pipeline Engine (`src/server.py`)
Orchestrates a robust 5-phase execution flow running asynchronously in the background:
* **Phase 1: Planning Agent ([planner.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/planner.py))**
  * Uses **Groq's Llama 3.3-70B** to break down research queries into 8 to 20 distinct, non-overlapping noun-phrase topics suited for web queries.
* **Phase 2: Search Agent ([searcher.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/searcher.py))**
  * Spawns multi-threaded network workers (`ThreadPoolExecutor`) querying the **Tavily Search API** in parallel.
  * Filters out low-confidence search results using a custom relevance threshold (score > 0.70).
* **Phase 3: Normalizer Agent ([normalizer.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/normalizer.py))**
  * Synthesizes raw page text into structured summaries (60–120 words) and key takeaways (3–6 bullet points).
  * Executes normalization tasks in parallel and implements **API Key Rotation** (up to 5 rotating keys: `NORMALIZER_ONE` through `NORMALIZER_FIVE`) to circumvent Groq rate limits.
  * Validates outputs directly into structured JSON format via Pydantic model configurations.
* **Phase 4: Compiler Agent ([compiler.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/agents/compiler.py))**
  * Integrates the normalized summaries, key points, and verified source citations into a unified, academic-grade research paper.
* **Phase 5: PDF Engine ([pdf_generator.py](file:///c:/Users/vijay/Desktop/Research%20Agent/src/pdf_generator.py))**
  * Leverages **ReportLab** to generate styled, print-ready PDF reports.
  * Incorporates a custom two-pass `NumberedCanvas` to draw dynamic "Page X of Y" footers and top running headers (suppressed on the cover page).
  * Features a corporate Deep Teal color scheme (`#115e59` / `#0f766e`) with styled cover page metadata blocks, executive overview summaries, and shaded citation tables.

### 3. Demo Intercept Mode
* To enable instant evaluation without active API keys or web request latencies, entering the query `"drug discovery using machine learning"` triggers a mock run.
* This mode loads pre-cached web evidence (`evidence.json`) and demonstrates the full planning, searching, normalizing, compiling, and PDF generation steps in seconds.

---

## 📂 Codebase Architecture

```directory
Research Agent/
├── main.py                   # Server entrypoint (Uvicorn launcher)
├── requirements.txt           # Dependency specifications
├── evidence.json              # Cached web evidence database for demo queries
├── models/
│   ├── __init__.py
│   └── state.py              # Pydantic schemas (State, Evidence, NormalizedEvidence)
├── notebooks/
│   └── workspace.ipynb       # Jupyter notebook workspace
├── src/
│   ├── index.html            # Frontend SPA Web Dashboard
│   ├── pdf_generator.py      # Custom ReportLab PDF styling engine
│   ├── server.py             # FastAPI App, REST endpoints, and pipeline execution
│   └── agents/
│       ├── __init__.py
│       ├── planner.py        # Planning agent logic (Groq / Llama-3.3-70B)
│       ├── searcher.py       # Parallel searcher using Tavily API
│       ├── normalizer.py     # Content synthesis agents with key rotation
│       └── compiler.py       # Master synthesis and compiling agent
```

---

## 🔌 API Documentation

FastAPI exposes the following RESTful interface:

* **`POST /api/research`**
  * Initiates a background research process.
  * **Payload:** `{"query": "<search_query>"}`
* **`GET /api/status`**
  * Retrieves real-time pipeline status, progress percentage, log streams, and identified sub-tasks.
* **`GET /api/report`**
  * Retrieves the synthesized report and collections of raw and normalized evidence.
* **`GET /api/download-pdf`**
  * Serves the generated PDF file stream.
* **`GET /`**
  * Serves the frontend single-page web dashboard.

---

## ⚙️ Setup and Installation

### 1. Prerequisites
* Python 3.10 or higher.
* An active internet connection.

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
