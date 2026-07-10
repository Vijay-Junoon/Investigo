import os
import datetime
import threading
import traceback
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from models.state import State
from src.agents.planner import plan_tasks
from src.agents.searcher import search
from src.agents.normalizer import normalize_content
from src.agents.compiler import compile_report
from src.pdf_generator import generate_pdf

app = FastAPI(title="AI Research System")

# Pydantic models for API
class ResearchRequest(BaseModel):
    query: str

class ResearchJob:
    def __init__(self):
        self.state = State()
        self.is_running = False
        self.logs = []
        self.progress = 0.0
        self.status = "idle"  # idle, planning, searching, normalizing, compiling, completed, failed
        self.pdf_filepath = None
        self.lock = threading.Lock()

    def log(self, message: str):
        t = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.logs.append(f"[{t}] {message}")
        print(f"[Research Server] {message}")

    def run_pipeline(self, query: str):
        with self.lock:
            self.is_running = True
            self.progress = 0.0
            self.logs = []
            self.status = "planning"
            self.pdf_filepath = None
            self.state = State(query=query)

        try:
            # 1. Planning
            self.log(f"Phase 1/5: Starting research planning agent for query: '{query}'...")
            plan_tasks(self.state)
            self.log(f"Success: Planner decomposed query into {len(self.state.tasks)} distinct topics.")
            
            # 2. Searching
            with self.lock:
                self.status = "searching"
                self.progress = 25.0
            self.log("Phase 2/5: Launching multi-threaded web searcher (Tavily API)...")
            search(self.state)
            self.log(f"Success: Searcher collected {len(self.state.evidence)} raw search results from the web.")
            
            # 3. Normalizing
            with self.lock:
                self.status = "normalizing"
                self.progress = 55.0
            self.log("Phase 3/5: Normalizing and synthesizing content using LLM agents in parallel...")
            normalize_content(self.state)
            self.log(f"Success: Synthesized findings for {len(self.state.normalized_evidence)} topics.")
            
            # 4. Compiling Report
            with self.lock:
                self.status = "compiling"
                self.progress = 80.0
            self.log("Phase 4/5: Compiling markdown research report...")
            compile_report(self.state)
            self.log("Success: Markdown report compiled successfully.")
            
            # 5. Generating PDF
            with self.lock:
                self.status = "pdf_generation"
                self.progress = 95.0
            self.log("Phase 5/5: Generating formatted PDF summary dossier...")
            safe_query = "".join([c if c.isalnum() else "_" for c in query])
            pdf_name = f"research_{safe_query}.pdf"
            generate_pdf(self.state, pdf_name)
            
            with self.lock:
                self.pdf_filepath = pdf_name
                self.status = "completed"
                self.progress = 100.0
            self.log("Research investigation completed successfully! Dossier is ready for download.")
            
        except Exception as e:
            with self.lock:
                self.status = "failed"
            err_str = str(e)
            if "429" in err_str or "rate_limit" in err_str.lower() or "credits" in err_str.lower() or "limit reached" in err_str.lower():
                self.log("⚠️ PIPELINE FAILURE: Not enough API credits or rate limit reached right now. The model service is throttled.")
            else:
                self.log(f"CRITICAL ERROR in agent execution pipeline: {e}")
            tb = traceback.format_exc()
            self.log(tb)
        finally:
            with self.lock:
                self.is_running = False

# Global job instance
job = ResearchJob()

@app.post("/api/research")
def start_research(request: ResearchRequest, background_tasks: BackgroundTasks):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    if job.is_running:
        raise HTTPException(status_code=400, detail="A research process is already in progress.")
        
    job.log(f"Received request for research query: '{request.query}'")
    background_tasks.add_task(job.run_pipeline, request.query)
    return {"message": "Research started.", "query": request.query}

@app.get("/api/status")
def get_status():
    return {
        "status": job.status,
        "is_running": job.is_running,
        "progress": job.progress,
        "logs": job.logs,
        "tasks": job.state.tasks,
        "evidence_count": len(job.state.evidence),
        "normalized_count": len(job.state.normalized_evidence),
        "has_report": bool(job.state.report)
    }

@app.get("/api/report")
def get_report():
    return {
        "query": job.state.query,
        "tasks": job.state.tasks,
        "evidence": [e.model_dump() for e in job.state.evidence],
        "normalized_evidence": [n.model_dump() for n in job.state.normalized_evidence],
        "report": job.state.report
    }

@app.get("/api/download-pdf")
def download_pdf():
    if not job.pdf_filepath or not os.path.exists(job.pdf_filepath):
        raise HTTPException(status_code=404, detail="PDF has not been generated yet.")
    return FileResponse(
        job.pdf_filepath, 
        media_type="application/pdf", 
        filename=os.path.basename(job.pdf_filepath)
    )

@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if not os.path.exists(index_path):
        return "<h3>index.html not found. Please wait until server files are written.</h3>"
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()
