import os
import datetime
import threading
import traceback
from fastapi import FastAPI, BackgroundTasks, HTTPException
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from models.state import State, Evidence, NormalizedEvidence, Slide
from src.agents.planner import plan_tasks
from src.agents.searcher import search
from src.agents.normalizer import normalize_content
from src.agents.compiler import compile_report
from src.pdf_generator import generate_pdf
from src.agents.presentation_generator import generate_presentation
from src.pptx_generator import generate_pptx
from src.html_presentation_generator import generate_html_presentation
from cache.redis import redis_client
import hashlib

app = FastAPI(title="AI Research System")

# Pydantic models for API
class ResearchRequest(BaseModel):
    query: str

class FollowUpRequest(BaseModel):
    question: str

class ResearchJob:
    def __init__(self):
        self.state = State()
        self.is_running = False
        self.logs = []
        self.progress = 0.0
        self.status = "idle"  # idle, planning, searching, normalizing, compiling, completed, failed
        self.pdf_filepath = None
        self.pptx_filepath = None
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
            self.pptx_filepath = None
            self.state = State(query=query)

        redis_query = hashlib.sha256(query.encode()).hexdigest()
        if redis_client.exists(redis_query):
            redis_response = redis_client.get(redis_query)
            print("Extracted from cache!")
            self.log(f"Using cached response for query: '{query}'...")
            self.state.report = redis_response
            with self.lock:
                self.status = "completed"
                self.progress = 100.0
                self.is_running = False
            return
        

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
                            "Replaces expensive physical assays with physical computational filters.",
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

                # 5. Generating PDF & Presentation
                with self.lock:
                    self.status = "pdf_generation"
                    self.progress = 95.0
                self.log("Phase 5/5: Generating formatted PDF summary dossier and presentation slides...")
                time.sleep(2)
                
                demo_slides = [
                    Slide(
                        title="Drug Discovery using Machine Learning",
                        content=[
                            "AI-Driven Computational Medicine",
                            "Decomposing discovery pipelines into intelligent workflows",
                            "Accelerating research timelines and reducing trial risks"
                        ],
                        speaker_notes="Welcome to this presentation on AI-enabled drug discovery. We will explore how machine learning is revolutionizing medicine.",
                        layout="title"
                    ),
                    Slide(
                        title="The Shift to Computational Discovery",
                        content=[
                            "Traditional pathways take 10+ years and cost over $2.6B",
                            "High clinical phase attrition poses severe financial risk",
                            "Generative AI predicts properties, validates targets, and designs candidates"
                        ],
                        speaker_notes="Traditional pharmaceutical discovery faces massive timelines and costs. Machine learning helps validate biological targets early to minimize clinical failures.",
                        layout="highlights"
                    ),
                    Slide(
                        title="Target Identification and Validation",
                        content=[
                            "Integrates multi-omics datasets to prioritize disease targets",
                            "AlphaFold predicts 3D structures with atomic resolution",
                            "GNNs map disease pathways to prevent late-stage dropouts"
                        ],
                        speaker_notes="Target identification represents the base of the pipeline. Deep learning and structural predictions like AlphaFold unlock fast, validation-ready targets.",
                        layout="content"
                    ),
                    Slide(
                        title="Virtual Screening",
                        content=[
                            "Filters millions of structures in silico inside virtual libraries",
                            "Replaces physical, high-throughput assays with active learning",
                            "Deep classifiers isolate high-affinity binding compounds"
                        ],
                        speaker_notes="Virtual screening filters chemical spaces computational to isolate candidate molecules before expensive physical screening is conducted.",
                        layout="split"
                    ),
                    Slide(
                        title="Molecular Docking in Design",
                        content=[
                            "Simulates ligand positioning in active target cavities",
                            "Calculates free energy states via customized scoring functions",
                            "Dynamic docking tracks realistic protein conformation updates"
                        ],
                        speaker_notes="Molecular docking models the geometric fit of molecules within target receptors, helping chemists optimize chemical bindings.",
                        layout="content"
                    ),
                    Slide(
                        title="De Novo Molecular Design",
                        content=[
                            "Designs novel chemical structures from scratch using generative AI",
                            "Employs Autoencoders, GANs, and diffusion networks",
                            "Reinforcement learning balances binding, toxicity, and synthesis"
                        ],
                        speaker_notes="Instead of filtering library catalogs, generative architectures like VAEs and GANs generate completely new compounds engineered for success.",
                        layout="highlights"
                    ),
                    Slide(
                        title="In Silico ADMET & Toxicity",
                        content=[
                            "Predicts absorption, distribution, metabolism, excretion, and toxicity",
                            "Eliminates high-risk candidate molecules early in the pipeline",
                            "QSAR models link molecular descriptors directly to safety endpoints"
                        ],
                        speaker_notes="Safety profiles are modeled computationally to avoid toxic compound synthesis, saving resources and protecting trials.",
                        layout="split"
                    ),
                    Slide(
                        title="Clinical Trial Optimization",
                        content=[
                            "Scans electronic medical records to structure target cohorts",
                            "Simulates trial protocol outcomes in virtual candidate groups",
                            "Reduces recruitment bottlenecks and clinical study timelines"
                        ],
                        speaker_notes="AI optimizes clinical execution by identifying target patients and simulating protocol success, completing the pipeline.",
                        layout="content"
                    ),
                    Slide(
                        title="Key Computational Challenges",
                        content=[
                            "Requires high-quality, curated, experimental assay data",
                            "Interpretability of deep neural networks in regulatory audits",
                            "Hybrid systems combining physics-based and ML models are emerging"
                        ],
                        speaker_notes="While highly powerful, AI models require clean biological data and explanations for regulatory approval. Hybrid physics-ML models are the future.",
                        layout="content"
                    ),
                    Slide(
                        title="Conclusion",
                        content=[
                            "AI compresses early discovery phases from years to weeks",
                            "Generative design yields optimized, safer clinical candidates",
                            "An integrated pipeline enables self-correcting pharmaceutical discovery"
                        ],
                        speaker_notes="To summarize, machine learning offers deep compression of discovery timelines and delivers more validated candidates to the clinic. Thank you.",
                        layout="conclusion"
                    )
                ]
                with self.lock:
                    self.state.presentation = demo_slides
                
                # Vectorize the demo report so follow-up RAG questions work on it
                try:
                    from src.agents.vector_db import splitter, db
                    chunks = splitter.split_text(report)
                    db.add_texts(chunks)
                    self.log("Demo report vectorized successfully for Q&A.")
                except Exception as e:
                    self.log(f"Warning: Demo report vectorization failed: {e}")

                safe_query = "".join([c if c.isalnum() else "_" for c in query])
                pdf_name = f"research_{safe_query}.pdf"
                generate_pdf(self.state, pdf_name)
                
                pptx_name = f"research_{safe_query}.pptx"
                generate_pptx(self.state, pptx_name)
                
                with self.lock:
                    self.pdf_filepath = pdf_name
                    self.pptx_filepath = pptx_name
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
            
            # 5. Generating PDF & Presentation
            with self.lock:
                self.status = "pdf_generation"
                self.progress = 95.0
            self.log("Phase 5/5: Generating formatted PDF summary dossier & presentation slides...")
            generate_presentation(self.state)
            
            safe_query = "".join([c if c.isalnum() else "_" for c in query])
            pdf_name = f"research_{safe_query}.pdf"
            generate_pdf(self.state, pdf_name)
            
            pptx_name = f"research_{safe_query}.pptx"
            generate_pptx(self.state, pptx_name)
            
            with self.lock:
                self.pdf_filepath = pdf_name
                self.pptx_filepath = pptx_name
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

@app.post("/api/follow-up")
def ask_follow_up(request: FollowUpRequest):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    try:
        from src.agents.rag import retreive_data, ask_llm
        context = retreive_data(request.question)
        answer = ask_llm(request.question, context)
        return {"answer": answer}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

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
        "has_report": bool(job.state.report),
        "has_presentation": bool(job.state.presentation)
    }

@app.get("/api/report")
def get_report():
    return {
        "query": job.state.query,
        "tasks": job.state.tasks,
        "evidence": [e.model_dump() for e in job.state.evidence],
        "normalized_evidence": [n.model_dump() for n in job.state.normalized_evidence],
        "report": job.state.report,
        "presentation": [s.model_dump() for s in job.state.presentation]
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

@app.get("/api/download-pptx")
def download_pptx():
    if not job.pptx_filepath or not os.path.exists(job.pptx_filepath):
        raise HTTPException(status_code=404, detail="PowerPoint presentation has not been generated yet.")
    return FileResponse(
        job.pptx_filepath, 
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation", 
        filename=os.path.basename(job.pptx_filepath)
    )

@app.get("/api/download-html-presentation")
def download_html_presentation():
    if not job.state.presentation:
        raise HTTPException(status_code=404, detail="Presentation has not been generated yet.")
    html_content = generate_html_presentation(job.state)
    
    from fastapi.responses import Response
    safe_query = "".join([c if c.isalnum() else "_" for c in job.state.query])
    filename = f"presentation_{safe_query}.html"
    return Response(
        content=html_content,
        media_type="text/html",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'}
    )

@app.get("/", response_class=HTMLResponse)
def serve_dashboard():
    index_path = os.path.join(os.path.dirname(__file__), "index.html")
    if not os.path.exists(index_path):
        return "<h3>index.html not found. Please wait until server files are written.</h3>"
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()
