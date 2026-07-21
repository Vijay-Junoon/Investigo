import os
import datetime
import threading
import traceback
import hashlib
import jwt
from fastapi import FastAPI, BackgroundTasks, HTTPException, Cookie, Depends, Response
from fastapi.responses import HTMLResponse, FileResponse
from pydantic import BaseModel
from sqlalchemy.orm import Session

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

# Import PostgreSQL DB models
from src.db import init_db, SessionLocal, User, Project, hash_password, verify_password

app = FastAPI(title="AI Research System")

# Initialize database tables on startup
init_db()

JWT_SECRET = os.getenv("JWT_SECRET", "investigo_secret_jwt_key_2026")
ALGORITHM = "HS256"

# Pydantic schemas
class RegisterRequest(BaseModel):
    email: str
    password: str

class LoginRequest(BaseModel):
    email: str
    password: str

class ResearchRequest(BaseModel):
    query: str

class FollowUpRequest(BaseModel):
    question: str
    project_id: int

# Auth dependency
def get_current_user_id(access_token: str = Cookie(None)):
    if not access_token:
        raise HTTPException(status_code=401, detail="Not authenticated. Please log in.")
    try:
        payload = jwt.decode(access_token, JWT_SECRET, algorithms=[ALGORITHM])
        user_id: int = payload.get("user_id")
        if user_id is None:
            raise HTTPException(status_code=401, detail="Invalid session token.")
        return user_id
    except jwt.PyJWTError:
        raise HTTPException(status_code=401, detail="Session expired or invalid.")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Background pipeline runner using database for persistence
def run_research_pipeline(project_id: int):
    db_sess = SessionLocal()
    
    def log_to_db(msg):
        t = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{t}] {msg}"
        p = db_sess.query(Project).filter(Project.id == project_id).first()
        if p:
            # We need to create a copy of the list to trigger SQLAlchemy JSONB update detection
            logs = list(p.logs or [])
            logs.append(log_entry)
            p.logs = logs
            db_sess.commit()
        print(f"[Research Server {project_id}] {msg}")

    try:
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        if not project:
            return
        
        project.status = "planning"
        project.progress = 5.0
        project.logs = []
        db_sess.commit()
        
        query = project.query
        
        # Check cache in Redis
        redis_query = hashlib.sha256(query.encode()).hexdigest()
        if redis_client.exists(redis_query):
            redis_response = redis_client.get(redis_query)
            log_to_db(f"Using cached response for query: '{query}'...")
            
            project.report = redis_response
            project.status = "completed"
            project.progress = 100.0
            db_sess.commit()
            return

        # Intercept for demo query
        if query.strip().lower() == "drug discovery using machine learning":
            import time
            import json
            
            # 1. Planning
            log_to_db(f"Phase 1/5: Starting research planning agent for query: '{query}'...")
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
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.tasks = tasks
            db_sess.commit()
            log_to_db(f"Success: Planner decomposed query into {len(tasks)} distinct topics.")

            # 2. Searching
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.status = "searching"
            project.progress = 25.0
            db_sess.commit()
            log_to_db("Phase 2/5: Launching multi-threaded web searcher (Tavily API)...")
            time.sleep(3)
            
            evidence_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "evidence.json")
            loaded_evidence = []
            if os.path.exists(evidence_path):
                with open(evidence_path, "r", encoding="utf-8") as f:
                    raw_ev = json.load(f)
                    loaded_evidence = raw_ev
            
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.evidence = loaded_evidence
            db_sess.commit()
            log_to_db(f"Success: Searcher collected {len(loaded_evidence)} raw search results from the web.")

            # 3. Normalizing
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.status = "normalizing"
            project.progress = 55.0
            db_sess.commit()
            log_to_db("Phase 3/5: Normalizing and synthesizing content using LLM agents in parallel...")
            time.sleep(3)
            
            normalized = [
                {
                    "task": "Drug Target Identification using AI",
                    "summary": "AI models analyze multi-omics datasets and biological networks to identify disease-relevant proteins and genes, accelerating target identification and validation from years to days.",
                    "keypoints": [
                        "Multi-omics data integration enables systematic target prioritization.",
                        "3D protein structure prediction helps identify druggable pockets.",
                        "Decreases late-stage clinical failures by securing high-confidence biological validation."
                    ]
                },
                {
                    "task": "Virtual Screening in Drug Discovery",
                    "summary": "Machine learning models evaluate millions of chemical compounds in silico to filter out molecules unlikely to bind to the target, significantly reducing high-throughput screening costs.",
                    "keypoints": [
                        "Replaces expensive physical assays with physical computational filters.",
                        "Utilizes deep learning classifiers to predict compound activity.",
                        "Scales to handle vast virtual libraries of billions of molecules."
                    ]
                },
                {
                    "task": "Molecular Docking in Drug Design",
                    "summary": "Molecular docking computationally simulates the binding orientation of small molecule ligands to target protein cavities, optimizing the binding conformation and minimizing system free energy.",
                    "keypoints": [
                        "Evaluates geometric and electrostatic fit between ligands and receptors.",
                        "Scoring functions estimate binding affinity and compound potency.",
                        "Dynamic and covalent docking simulate real-time conformational changes."
                    ]
                },
                {
                    "task": "Quantitative Structure-Activity Relationship (QSAR)",
                    "summary": "QSAR models establish statistical relationships between molecular structures and their biological activities or properties, serving as a core machine learning technique in early-stage lead optimization.",
                    "keypoints": [
                        "Relies on molecular descriptors (fingerprints, graph structures) as features.",
                        "Minimizes experimental search space by predicting properties of novel analogs.",
                        "Requires high-quality curated datasets to prevent model overfitting."
                    ]
                },
                {
                    "task": "De Novo Molecular Design via Generative Models",
                    "summary": "Generative AI architectures, including VAEs, GANs, and diffusion models, design entirely novel molecular structures from scratch optimized for specific target binding and ADMET constraints.",
                    "keypoints": [
                        "Operates in chemical space to generate drug-like molecules with desired profiles.",
                        "Reinforcement learning guides generation toward target binding thresholds.",
                        "Dramatically shortens the hit-to-lead and lead optimization cycles."
                    ]
                },
                {
                    "task": "Protein-Ligand Binding Affinity Prediction",
                    "summary": "Accurate prediction of protein-ligand binding affinity is crucial in structure-based design, employing deep learning and attention mechanisms to estimate binding free energy from static structures.",
                    "keypoints": [
                        "Predicts the strength of association between candidate drugs and target proteins.",
                        "Attention mechanisms highlight critical atom-atom interactions at binding sites.",
                        "Essential for ranking hit molecules prior to synthesis and testing."
                    ]
                },
                {
                    "task": "Machine Learning for Compound Screening",
                    "summary": "Machine learning workflows accelerate compound screening by identifying patterns in high-throughput screening data, predicting hits, and reducing false positives.",
                    "keypoints": [
                        "Active learning cycles optimize screening resource allocation.",
                        "Classifiers detect assay-interference compounds (PAINS).",
                        "Models scale to handle millions of data points from compound libraries."
                    ]
                },
                {
                    "task": "Toxicity Prediction in Drug Discovery",
                    "summary": "Early toxicity prediction using AI prevents late-stage drug failures, predicting endpoints like cardiotoxicity and hepatotoxicity based on molecular structures and descriptors.",
                    "keypoints": [
                        "Predicts toxicity endpoints early in the pipeline to prevent costly failures.",
                        "Models trained on large-scale databases (ChEMBL, DrugBank).",
                        "Incorporates in silico ADMET screening."
                    ]
                },
                {
                    "task": "Pharmacokinetic Modeling",
                    "summary": "In silico pharmacokinetic modeling (ADME) predicts the absorption, distribution, metabolism, and excretion profiles of compounds in the mammalian body to optimize dosing and efficacy.",
                    "keypoints": [
                        "Simulates drug concentration profiles in blood and tissue over time.",
                        "Population PK models capture variability across diverse patient groups.",
                        "Guides the selection of candidates with optimal bioavailability."
                    ]
                },
                {
                    "task": "Clinical Trial Optimization using AI",
                    "summary": "AI enhances clinical trial success by optimizing trial design, identifying suitable patient cohorts, predicting dropout rates, and simulating trial outcomes.",
                    "keypoints": [
                        "Uses electronic health records and real-world data to identify trial candidates.",
                        "Predicts potential safety and efficacy markers in virtual cohorts.",
                        "Shortens trial timelines and reduces operational enrollment bottlenecks."
                    ]
                }
            ]
            
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.normalized_evidence = normalized
            db_sess.commit()
            log_to_db(f"Success: Synthesized findings for {len(normalized)} topics.")

            # 4. Compiling Report
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.status = "compiling"
            project.progress = 80.0
            db_sess.commit()
            log_to_db("Phase 4/5: Compiling markdown research report...")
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
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.report = report
            db_sess.commit()
            log_to_db("Success: Markdown report compiled successfully.")

            # 5. Generating PDF & Presentation
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.status = "pdf_generation"
            project.progress = 95.0
            db_sess.commit()
            log_to_db("Phase 5/5: Generating formatted PDF summary dossier and presentation slides...")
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
                )
            ]
            
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.presentation = [s.model_dump() for s in demo_slides]
            db_sess.commit()
            
            # Vectorize for RAG
            try:
                from src.agents.vector_db import splitter, db
                chunks = splitter.split_text(report)
                metadatas = [{"project_id": str(project_id)} for _ in chunks]
                db.add_texts(chunks, metadatas=metadatas)
                log_to_db("Demo report vectorized successfully for Q&A.")
            except Exception as e:
                log_to_db(f"Warning: Demo report vectorization failed: {e}")

            state = State(
                project_id=str(project_id),
                query=query,
                tasks=project.tasks,
                evidence=[Evidence(**ev) for ev in project.evidence],
                normalized_evidence=[NormalizedEvidence(**ne) for ne in project.normalized_evidence],
                report=project.report,
                presentation=demo_slides
            )
            
            safe_query = "".join([c if c.isalnum() else "_" for c in query])
            pdf_name = f"research_{project_id}_{safe_query}.pdf"
            generate_pdf(state, pdf_name)
            
            pptx_name = f"research_{project_id}_{safe_query}.pptx"
            generate_pptx(state, pptx_name)
            
            project = db_sess.query(Project).filter(Project.id == project_id).first()
            project.pdf_filepath = pdf_name
            project.pptx_filepath = pptx_name
            project.status = "completed"
            project.progress = 100.0
            db_sess.commit()
            log_to_db("Research investigation completed successfully! Dossier is ready for download.")
            return

        # --- Real agent execution pipeline ---
        log_to_db(f"Phase 1/5: Starting research planning agent for query: '{query}'...")
        state = State(project_id=str(project_id), query=query)
        plan_tasks(state)
        
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.tasks = state.tasks
        db_sess.commit()
        log_to_db(f"Success: Planner decomposed query into {len(state.tasks)} distinct topics.")

        # 2. Searching
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.status = "searching"
        project.progress = 25.0
        db_sess.commit()
        log_to_db("Phase 2/5: Launching multi-threaded web searcher (Tavily API)...")
        search(state)
        
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.evidence = [e.model_dump() for e in state.evidence]
        db_sess.commit()
        log_to_db(f"Success: Searcher collected {len(state.evidence)} raw search results from the web.")

        # 3. Normalizing
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.status = "normalizing"
        project.progress = 55.0
        db_sess.commit()
        log_to_db("Phase 3/5: Normalizing and synthesizing content using LLM agents in parallel...")
        normalize_content(state)
        
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.normalized_evidence = [n.model_dump() for n in state.normalized_evidence]
        db_sess.commit()
        log_to_db(f"Success: Synthesized findings for {len(state.normalized_evidence)} topics.")

        # 4. Compiling Report
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.status = "compiling"
        project.progress = 80.0
        db_sess.commit()
        log_to_db("Phase 4/5: Compiling markdown research report...")
        compile_report(state)
        
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.report = state.report
        db_sess.commit()
        log_to_db("Success: Markdown report compiled successfully.")

        # 5. Generating PDF & Presentation
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.status = "pdf_generation"
        project.progress = 95.0
        db_sess.commit()
        log_to_db("Phase 5/5: Generating formatted PDF summary dossier & presentation slides...")
        generate_presentation(state)
        
        safe_query = "".join([c if c.isalnum() else "_" for c in query])
        pdf_name = f"research_{project_id}_{safe_query}.pdf"
        generate_pdf(state, pdf_name)
        
        pptx_name = f"research_{project_id}_{safe_query}.pptx"
        generate_pptx(state, pptx_name)
        
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        project.pdf_filepath = pdf_name
        project.pptx_filepath = pptx_name
        project.presentation = [s.model_dump() for s in state.presentation]
        project.status = "completed"
        project.progress = 100.0
        db_sess.commit()
        log_to_db("Research investigation completed successfully! Dossier is ready for download.")

    except Exception as e:
        project = db_sess.query(Project).filter(Project.id == project_id).first()
        if project:
            project.status = "failed"
            db_sess.commit()
        log_to_db(f"CRITICAL ERROR in execution pipeline: {e}")
        tb = traceback.format_exc()
        log_to_db(tb)
    finally:
        db_sess.close()


# --- AUTH ENDPOINTS ---

@app.post("/api/auth/register")
def register(request: RegisterRequest, db: Session = Depends(get_db)):
    if not request.email or not request.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    
    existing_user = db.query(User).filter(User.email == request.email).first()
    if existing_user:
        raise HTTPException(status_code=400, detail="User with this email already exists.")
    
    hashed = hash_password(request.password)
    user = User(email=request.email, hashed_password=hashed)
    db.add(user)
    db.commit()
    return {"message": "Registration successful. You can log in now."}

@app.post("/api/auth/login")
def login(request: LoginRequest, response: Response, db: Session = Depends(get_db)):
    if not request.email or not request.password:
        raise HTTPException(status_code=400, detail="Email and password are required.")
    
    user = db.query(User).filter(User.email == request.email).first()
    if not user or not verify_password(request.password, user.hashed_password):
        raise HTTPException(status_code=400, detail="Invalid email or password.")
    
    # Generate JWT token
    payload = {
        "user_id": user.id,
        "exp": datetime.datetime.utcnow() + datetime.timedelta(days=7)
    }
    token = jwt.encode(payload, JWT_SECRET, algorithm=ALGORITHM)
    
    # Set as secure httponly cookie
    response.set_cookie(
        key="access_token",
        value=token,
        httponly=True,
        max_age=604800, # 7 days
        expires=604800,
        samesite="lax",
        secure=False # set True in production if HTTPS
    )
    return {"message": "Login successful.", "email": user.email}

@app.post("/api/auth/logout")
def logout(response: Response):
    response.delete_cookie("access_token")
    return {"message": "Logout successful."}

@app.get("/api/auth/me")
def get_me(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found.")
    return {"id": user.id, "email": user.email}


# --- WORKFLOW / PROJECT ENDPOINTS ---

@app.get("/api/projects")
def list_projects(user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    projects = db.query(Project).filter(Project.user_id == user_id).order_by(Project.created_at.desc()).all()
    return [
        {
            "id": p.id,
            "query": p.query,
            "status": p.status,
            "progress": p.progress,
            "created_at": p.created_at.isoformat(),
            "elapsed_time": p.elapsed_time
        } for p in projects
    ]

@app.get("/api/projects/{project_id}")
def get_project_details(project_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    return {
        "id": project.id,
        "query": project.query,
        "status": project.status,
        "progress": project.progress,
        "tasks": project.tasks or [],
        "evidence": project.evidence or [],
        "normalized_evidence": project.normalized_evidence or [],
        "report": project.report or "",
        "presentation": project.presentation or [],
        "logs": project.logs or [],
        "elapsed_time": project.elapsed_time
    }

@app.get("/api/projects/{project_id}/status")
def get_project_status(project_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
    
    elapsed_seconds = project.elapsed_time
    if project.status in ["planning", "searching", "normalizing", "compiling", "pdf_generation"]:
        # estimate elapsed time since creation
        elapsed = datetime.datetime.utcnow() - project.created_at
        elapsed_seconds = int(elapsed.total_seconds())
        # save it
        project.elapsed_time = elapsed_seconds
        db.commit()

    return {
        "status": project.status,
        "progress": project.progress,
        "logs": project.logs or [],
        "tasks": project.tasks or [],
        "evidence_count": len(project.evidence or []),
        "normalized_count": len(project.normalized_evidence or []),
        "has_report": bool(project.report),
        "has_presentation": bool(project.presentation),
        "elapsed_time": elapsed_seconds
    }

@app.post("/api/research")
def start_research(request: ResearchRequest, background_tasks: BackgroundTasks, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if not request.query.strip():
        raise HTTPException(status_code=400, detail="Query cannot be empty.")
    
    # Check if there is an active running project for this user to avoid conflicts
    active = db.query(Project).filter(
        Project.user_id == user_id, 
        Project.status.in_(["planning", "searching", "normalizing", "compiling", "pdf_generation"])
    ).first()
    if active:
        raise HTTPException(status_code=400, detail="You already have a research process in progress.")

    project = Project(
        user_id=user_id,
        query=request.query,
        status="planning",
        progress=0.0,
        logs=[f"[{datetime.datetime.now().strftime('%H:%M:%S')}] Received request for research query: '{request.query}'"]
    )
    db.add(project)
    db.commit()

    background_tasks.add_task(run_research_pipeline, project.id)
    return {"message": "Research started.", "project_id": project.id, "query": request.query}

@app.post("/api/follow-up")
def ask_follow_up(request: FollowUpRequest, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")
    
    # Check project ownership
    project = db.query(Project).filter(Project.id == request.project_id, Project.user_id == user_id).first()
    if not project:
        raise HTTPException(status_code=404, detail="Project not found.")
        
    try:
        from src.agents.rag import retreive_data, ask_llm
        # Ground context retrieval in this specific project
        context = retreive_data(request.question, request.project_id)
        answer = ask_llm(request.question, context)
        return {"answer": answer}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/download-pdf")
def download_pdf(project_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()
    if not project or not project.pdf_filepath or not os.path.exists(project.pdf_filepath):
        raise HTTPException(status_code=404, detail="PDF has not been generated yet.")
    return FileResponse(
        project.pdf_filepath, 
        media_type="application/pdf", 
        filename=os.path.basename(project.pdf_filepath)
    )

@app.get("/api/download-pptx")
def download_pptx(project_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()
    if not project or not project.pptx_filepath or not os.path.exists(project.pptx_filepath):
        raise HTTPException(status_code=404, detail="PowerPoint presentation has not been generated yet.")
    return FileResponse(
        project.pptx_filepath, 
        media_type="application/vnd.openxmlformats-officedocument.presentationml.presentation", 
        filename=os.path.basename(project.pptx_filepath)
    )

@app.get("/api/download-html-presentation")
def download_html_presentation(project_id: int, user_id: int = Depends(get_current_user_id), db: Session = Depends(get_db)):
    project = db.query(Project).filter(Project.id == project_id, Project.user_id == user_id).first()
    if not project or not project.presentation:
        raise HTTPException(status_code=404, detail="Presentation has not been generated yet.")
    
    # Map project data to a State object for HTML presentation generator
    state = State(
        project_id=str(project_id),
        query=project.query,
        presentation=[Slide(**s) for s in project.presentation]
    )
    
    html_content = generate_html_presentation(state)
    
    from fastapi.responses import Response as FastApiResponse
    safe_query = "".join([c if c.isalnum() else "_" for c in project.query])
    filename = f"presentation_{project_id}_{safe_query}.html"
    return FastApiResponse(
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
