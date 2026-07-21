from langchain.agents import create_agent
from dotenv import load_dotenv
from models.state import State
import os
import hashlib
from src.agents.vector_db import splitter, db

from cache.redis import redis_client

load_dotenv()

def compile_report(state: State) -> State:
    """
    Compiler Agent that synthesizes the normalized summaries, keypoints, and citations
    into a comprehensive Markdown research report.
    """
    print("Compiler: Starting report compilation...")
    
    # Format the evidence and normalized summaries for the prompt
    topics_context = ""
    for norm in state.normalized_evidence:
        topics_context += f"### Topic: {norm.task}\n"
        topics_context += f"**Summary:** {norm.summary}\n"
        topics_context += "**Key Points:**\n"
        for kp in norm.keypoints:
            topics_context += f"- {kp}\n"
            
        # Add citations for this task
        citations = []
        for ev in state.evidence:
            if ev.task == norm.task:
                citations.append(f"[{ev.title}]({ev.url}) (Relevance Score: {ev.score:.2f})")
        
        if citations:
            topics_context += "**Sources & Citations:**\n"
            for cit in list(set(citations))[:5]: # limit to unique top 5 citations
                topics_context += f"- {cit}\n"
        topics_context += "\n"
        
    prompt = f"""
You are a Principal AI Research Scientist. Your objective is to compile a highly comprehensive, academic-grade, and beautifully formatted research paper/report based on the gathered findings for the research query:

Query: "{state.query}"

Below are the structured summaries, key points, and sources retrieved for the research topics:

{topics_context}

Your task is to write a cohesive, comprehensive, and well-structured markdown report. 

Requirements:
1. **Tone**: Objective, analytical, professional, and academic.
2. **Structure**:
   - **Title**: A professional, descriptive title at the top (H1).
   - **Executive Summary**: A high-level overview synthesizing the key themes and findings (2-3 paragraphs).
   - **Deep Dive Section**: A detailed exploration of each topic. Integrate the provided summaries, key points, and context. Do not just copy-paste; write a coherent narrative.
   - **Citations & References**: Integrate the sources as inline markdown hyperlinks (e.g. `[Virtru](https://www.virtru.com/blog/file-encryption/authentication)`) inside the paragraphs where relevant, and list them in a "References" section at the end of each topic or at the very end of the report.
   - **Future Outlook & Challenges**: Synthesize the overall challenges and future trends based on the topics.
3. **Format**: Make use of bold terms, formatted lists, blockquotes, and tables where helpful to make the report highly readable and visually striking.
4. **Length**: Be detailed and thorough. Do not summarize or omit topics.

Return ONLY the Markdown content. Do not wrap the output in triple backticks. Do not include any meta-commentary.
"""

    try:
        agent = create_agent(
            model="groq:llama-3.3-70b-versatile"
        )
        response = agent.invoke({"messages": prompt})
        state.report = response['messages'][-1].content
        report = state.report
        chunks = splitter.split_text(report)
        metadatas = [{"project_id": state.project_id} for _ in chunks] if state.project_id else None
        db.add_texts(chunks, metadatas=metadatas)
        print(f"Compiler: Compiled a report of {len(state.report)} characters.")
        redis_query = hashlib.sha256(state.query.encode()).hexdigest()
        redis_client.set(redis_query,state.report)
    except Exception as e:
        print(f"Compiler: Error compiling report: {e}")
        err_str = str(e)
        if "429" in err_str or "rate_limit" in err_str.lower() or "credits" in err_str.lower() or "limit reached" in err_str.lower():
            state.report = (
                f"# Research Dossier: {state.query}\n\n"
                "### ⚠️ Service Throttled: Not Enough Credits\n\n"
                "**The AI Compiler Agent has reached the active model credit limit or daily token quota.**\n\n"
                "We were unable to synthesize the final markdown paper right now. "
                "Please wait a few minutes for the rate limit window to reset, or check your API keys."
            )
        else:
            state.report = f"# Research Report: {state.query}\n\nError generating report content: {e}"
        
    return state
