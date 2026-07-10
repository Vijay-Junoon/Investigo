from langchain.agents import create_agent
from dotenv import load_dotenv
import json
from models.state import State

load_dotenv()

def plan_tasks(state: State) -> State:
    prompt = f"""
You are an expert research planner responsible for designing research plans.

Your objective is to break a research question into independent, non-overlapping research topics.

Requirements:

- Produce between 8 and 20 tasks.
- Each task should represent exactly one research concept.
- Tasks should be concise noun phrases.
- Tasks should be suitable as standalone web-search queries.
- Avoid redundancy and semantic overlap.
- If two concepts are parent/child, include only the level appropriate for comprehensive coverage.
- Organize tasks from foundational concepts to advanced topics.
- If the subject follows a workflow or pipeline, preserve that order.
- Include applications, challenges, ethics, and future directions when relevant.
- Prefer domain-specific terminology instead of generic wording.

Every task must be self-contained and unambiguous.

If a task name has multiple meanings across domains, qualify it with the appropriate field.

Good:
- World Representation in AI
- Environment Modeling for Intelligent Agents
- Autonomous Intelligent Systems
- Cognitive Maps in AI
- Decision Theory for Intelligent Agents

Bad:
- World Representation
- Autonomous Systems
- Environmental Modeling
- Simulation Theory

Return ONLY a valid JSON object matching exactly this schema:

{{
    "question": "{state.query}",
    "tasks": [
        "Task 1",
        "Task 2"
    ]
}}

Do not include Markdown.
Do not include explanations.
Do not wrap the JSON inside code fences.

Research Question:

{state.query}
"""
    agent = create_agent(
        model="groq:llama-3.3-70b-versatile"
    )

    result = agent.invoke({"messages":prompt})['messages'][-1].content
    result = json.loads(result.split('json')[-1].split('```')[0])['tasks']

    state.tasks = result
    return state


# print(plan_tasks("Explain about man in the middle attacks"))