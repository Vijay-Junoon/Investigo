from langchain.agents import create_agent
from langchain_groq import ChatGroq
from dotenv import load_dotenv
import os
from concurrent.futures import ThreadPoolExecutor
from models.state import Evidence, State, NormalizedEvidence
from langchain_openai import ChatOpenAI
from itertools import cycle

load_dotenv()

# Retrieve keys with fallback to main GROQ_API_KEY if specific keys are missing
main_key = os.getenv('GROQ_API_KEY')
keys = [
    os.getenv('NORMALIZER_ONE', main_key),
    os.getenv('NORMALIZER_TWO', main_key),
    os.getenv('NORMALIZER_THREE', main_key),
    os.getenv('NORMALIZER_FOUR', main_key),
    os.getenv('NORMALIZER_FIVE', main_key)
]

# Filter out empty keys
keys = [k for k in keys if k]

# Initialize agents
agents = [
    create_agent(
        model=ChatGroq(
            model="llama-3.3-70b-versatile",
            api_key=key,
            temperature=0,
        ),
        response_format=NormalizedEvidence
    )
    for key in keys
]

def create_batches(state: State):
    batches = []
    for task in state.tasks:
        batch = []
        for ev in state.evidence:
            if ev.task == task:
                batch.append(ev)
        batches.append((batch, task))
    print(f"Normalizer: {len(batches)} batches created.")
    return batches

def process_single_batch(args):
    batch, task, agent = args
    if not batch:
        return NormalizedEvidence(
            task=task,
            summary=f"No high-confidence search results were found for the topic '{task}'.",
            keypoints=[]
        )
        
    prompt = f"""
You are creating a structured knowledge base for a research system.

Given the provided content, generate a concise research summary.

Instructions:

1. Focus ONLY on the main topic discussed.
2. Do NOT write generic encyclopedia definitions unless the topic itself is a definition.
3. Write the summary specifically in the context of the research topic.
4. Capture the most important information.
5. Do not repeat information.
6. Ignore advertisements, navigation menus, references and unrelated text.
7. If multiple articles discuss the same topic, combine the information into one coherent summary.

Generate:

Summary
- 4–6 sentences
- 90–150 words
- Self-contained

Key Points
- 5–8 bullet points
- Each bullet should describe ONE unique idea.
- Avoid repeating the summary.
- Keep each bullet under 25 words.

Return ONLY the required JSON.

Content:

{[item.model_dump() for item in batch]}
"""
    try:
        response = agent.invoke({
            "messages": [
                {
                    "role": "user",
                    "content": prompt
                }
            ]
        })
        structured = response.get('structured_response')
        # Ensure task field matches the planned task name
        if structured:
            structured.task = task
            return structured
    except Exception as e:
        print(f"Error normalizing topic '{task}': {e}")
        err_str = str(e)
        if "429" in err_str or "rate_limit" in err_str.lower() or "credits" in err_str.lower() or "limit reached" in err_str.lower():
            return NormalizedEvidence(
                task=task,
                summary=f"Unable to generate summary for '{task}' because the API rate limit was exceeded (not enough credits right now).",
                keypoints=[]
            )
        
    return NormalizedEvidence(
        task=task,
        summary=f"Unable to generate summary for '{task}' due to an LLM error.",
        keypoints=[]
    )

def normalize_content(state: State) -> State:
    batches = create_batches(state)
    if not batches:
        state.normalized_evidence = []
        return state
        
    # Prepare arguments for thread pool
    thread_args = []
    for idx, (batch, task) in enumerate(batches):
        # Cycle through agents
        agent = agents[idx % len(agents)] if agents else None
        thread_args.append((batch, task, agent))
        
    print(f"Normalizer: Processing {len(batches)} batches in parallel...")
    with ThreadPoolExecutor(max_workers=min(len(keys), 5)) as executor:
        results = list(executor.map(process_single_batch, thread_args))
        
    state.normalized_evidence = results
    print(f"Normalizer: Completed normalizing {len(state.normalized_evidence)} topics.")
    return state
