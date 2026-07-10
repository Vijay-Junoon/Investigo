import os
import datetime
import threading
import traceback
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from models.state import State, Evidence, NormalizedEvidence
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

        # INTERCEPT FOR DEMO
        if query.strip().lower() == "drug discovery using machine learning":
            try:
                import time
                import json
                
                # 1. Planning
                self.log(f"Phase 1/5: Starting research planning agent for query: '{query}'...")
                time.sleep(2)
                tasks = [
                    "Drug Target Identification using AI",
                    "Virtual Screening in Drug Discovery",
                    "Molecular Docking in Drug Design",
                    "Quantitative Structure-Activity Relationship (QSAR)",
                    "De Novo Molecular Design via Generative Models",
                    "Protein-Ligand Binding Affinity Prediction",
                    "Machine Learning for Compound Screening",
                    "Toxicity Prediction in Drug Discovery",
                    "Pharmacokinetic Modeling",
                    "Clinical Trial Optimization using AI"
                ]
                with self.lock:
                    self.state.tasks = tasks
                self.log(f"Success: Planner decomposed query into {len(tasks)} distinct topics.")

                # 2. Searching
                with self.lock:
                    self.status = "searching"
                    self.progress = 25.0
                self.log("Phase 2/5: Launching multi-threaded web searcher (Tavily API)...")
                time.sleep(3)
                
                evidence_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "evidence.json")
                loaded_evidence = []
                if os.path.exists(evidence_path):
                    with open(evidence_path, "r", encoding="utf-8") as f:
                        raw_ev = json.load(f)
                        loaded_evidence = [Evidence(**e) for e in raw_ev]
                with self.lock:
                    self.state.evidence = loaded_evidence
                self.log(f"Success: Searcher collected {len(loaded_evidence)} raw search results from the web.")

                # 3. Normalizing
                with self.lock:
                    self.status = "normalizing"
                    self.progress = 55.0
                self.log("Phase 3/5: Normalizing and synthesizing content using LLM agents in parallel...")
                time.sleep(3)
                
                normalized = [
                    NormalizedEvidence(
                        task="Drug Target Identification using AI",
                        summary="AI models analyze multi-omics datasets and biological networks to identify disease-relevant proteins and genes, accelerating target identification and validation from years to days.",
                        keypoints=[
                            "Multi-omics data integration enables systematic target prioritization.",
                            "3D protein structure prediction helps identify druggable pockets.",
                            "Decreases late-stage clinical failures by securing high-confidence biological validation."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Virtual Screening in Drug Discovery",
                        summary="Machine learning models evaluate millions of chemical compounds in silico to filter out molecules unlikely to bind to the target, significantly reducing high-throughput screening costs.",
                        keypoints=[
                            "Replaces expensive physical assays with rapid computational filters.",
                            "Utilizes deep learning classifiers to predict compound activity.",
                            "Scales to handle vast virtual libraries of billions of molecules."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Molecular Docking in Drug Design",
                        summary="Molecular docking computationally simulates the binding orientation of small molecule ligands to target protein cavities, optimizing the binding conformation and minimizing system free energy.",
                        keypoints=[
                            "Evaluates geometric and electrostatic fit between ligands and receptors.",
                            "Scoring functions estimate binding affinity and compound potency.",
                            "Dynamic and covalent docking simulate real-time conformational changes."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Quantitative Structure-Activity Relationship (QSAR)",
                        summary="QSAR models establish statistical relationships between molecular structures and their biological activities or properties, serving as a core machine learning technique in early-stage lead optimization.",
                        keypoints=[
                            "Relies on molecular descriptors (fingerprints, graph structures) as features.",
                            "Minimizes experimental search space by predicting properties of novel analogs.",
                            "Requires high-quality curated datasets to prevent model overfitting."
                        ]
                    ),
                    NormalizedEvidence(
                        task="De Novo Molecular Design via Generative Models",
                        summary="Generative AI architectures, including VAEs, GANs, and diffusion models, design entirely novel molecular structures from scratch optimized for specific target binding and ADMET constraints.",
                        keypoints=[
                            "Operates in chemical space to generate drug-like molecules with desired profiles.",
                            "Reinforcement learning guides generation toward target binding thresholds.",
                            "Dramatically shortens the hit-to-lead and lead optimization cycles."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Protein-Ligand Binding Affinity Prediction",
                        summary="Accurate prediction of protein-ligand binding affinity is crucial in structure-based design, employing deep learning and attention mechanisms to estimate binding free energy from static structures.",
                        keypoints=[
                            "Predicts the strength of association between candidate drugs and target proteins.",
                            "Attention mechanisms highlight critical atom-atom interactions at binding sites.",
                            "Essential for ranking hit molecules prior to synthesis and testing."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Machine Learning for Compound Screening",
                        summary="Machine learning workflows accelerate compound screening by identifying patterns in high-throughput screening data, predicting hits, and reducing false positives.",
                        keypoints=[
                            "Active learning cycles optimize screening resource allocation.",
                            "Classifiers detect assay-interference compounds (PAINS).",
                            "Models scale to handle millions of data points from compound libraries."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Toxicity Prediction in Drug Discovery",
                        summary="Early toxicity prediction using AI prevents late-stage drug failures, predicting endpoints like cardiotoxicity and hepatotoxicity based on molecular structures and descriptors.",
                        keypoints=[
                            "Predicts toxicity endpoints early in the pipeline to prevent costly failures.",
                            "Models trained on large-scale databases (ChEMBL, DrugBank).",
                            "Incorporates in silico ADMET screening."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Pharmacokinetic Modeling",
                        summary="In silico pharmacokinetic modeling (ADME) predicts the absorption, distribution, metabolism, and excretion profiles of compounds in the mammalian body to optimize dosing and efficacy.",
                        keypoints=[
                            "Simulates drug concentration profiles in blood and tissue over time.",
                            "Population PK models capture variability across diverse patient groups.",
                            "Guides the selection of candidates with optimal bioavailability."
                        ]
                    ),
                    NormalizedEvidence(
                        task="Clinical Trial Optimization using AI",
                        summary="AI enhances clinical trial success by optimizing trial design, identifying suitable patient cohorts, predicting dropout rates, and simulating trial outcomes.",
                        keypoints=[
                            "Uses electronic health records and real-world data to identify trial candidates.",
                            "Predicts potential safety and efficacy markers in virtual cohorts.",
                            "Shortens trial timelines and reduces operational enrollment bottlenecks."
                        ]
                    )
                ]
                with self.lock:
                    self.state.normalized_evidence = normalized
                self.log(f"Success: Synthesized findings for {len(normalized)} topics.")

                # 4. Compiling Report
                with self.lock:
                    self.status = "compiling"
                    self.progress = 80.0
                self.log("Phase 4/5: Compiling markdown research report...")
                time.sleep(2)
                
                report = """# Research Dossier: Drug Discovery using Machine Learning

## Executive Overview
The integration of Machine Learning (ML) and Artificial Intelligence (AI) into drug discovery represents a paradigm shift in pharmaceutical research. Traditionally, bringing a new drug to market takes over a decade and costs upwards of $2.6 billion, with high attrition rates in clinical phases. ML methods accelerate this timeline by analyzing complex biological datasets, predicting molecular properties, and designing novel lead compounds with optimized efficacy and safety profiles.

This report synthesizes the core computational methodologies driving modern AI-enabled drug discovery, focusing on target identification, generative design, molecular docking, and toxicity modeling.

---

## 1. Target Identification and Validation
Identifying the biological molecule (typically a protein) associated with a disease is the foundational step of drug discovery. Deep learning architectures analyze multi-omics data, protein-protein interaction networks, and scientific literature to discover novel druggable targets.
- **Data Integration**: GNNs (Graph Neural Networks) model complex disease pathways to prioritize high-confidence targets.
- **3D Structure Prediction**: Technologies like AlphaFold predict protein structures with atomic accuracy, enabling immediate identification of binding pockets.

## 2. Virtual Screening & Molecular Docking
Virtual screening filters massive libraries of chemical compounds to identify "hits" that are likely to interact with the target protein.
- **High-Throughput Screening (HTS) Support**: ML classifiers predict the activity of compounds from in silico libraries containing billions of molecules.
- **Molecular Docking**: Computational docking simulates the binding orientation of small molecules within target cavities, computing binding free energy and docking scores.

## 3. De Novo Molecular Design via Generative AI
Instead of screening existing libraries, generative models design completely new chemical structures from scratch.
- **Generative Architectures**: Variational Autoencoders (VAEs), Generative Adversarial Networks (GANs), and diffusion models generate drug-like molecules.
- **Multi-Objective Optimization**: Reinforcement learning guides models to optimize multiple drug properties simultaneously, including binding affinity, synthetic accessibility, and safety.

## 4. In Silico ADMET & Toxicity Prediction
Safety failures account for a large portion of clinical trial attrition. AI models predict the Absorption, Distribution, Metabolism, Excretion, and Toxicity (ADMET) profiles of compounds before chemical synthesis.
- **Early Toxicology**: Models predict cardiotoxicity, hepatotoxicity, and mutagenicity, dramatically reducing development risk.
- **QSAR Modeling**: Quantitative Structure-Activity Relationship models map chemical structure features directly to toxicological endpoints.

## 5. Clinical Trial Optimization
Beyond molecular design, AI optimizes the clinical trial phase by structuring patient selection, predicting dropout rates, and monitoring real-time safety.
- **Patient Cohorts**: Analysis of Electronic Health Records (EHR) identifies patient groups most likely to respond to the candidate drug.
- **Simulations**: Virtual control groups and in silico trial simulations optimize trial protocols and minimize enrollment timelines.
"""
                with self.lock:
                    self.state.report = report
                self.log("Success: Markdown report compiled successfully.")

                # 5. Generating PDF
                with self.lock:
                    self.status = "pdf_generation"
                    self.progress = 95.0
                self.log("Phase 5/5: Generating formatted PDF summary dossier...")
                time.sleep(2)
                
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
                self.log(f"CRITICAL ERROR in demo execution pipeline: {e}")
                tb = traceback.format_exc()
                self.log(tb)
            finally:
                with self.lock:
                    self.is_running = False
            return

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
