from langchain.agents import create_agent
from dotenv import load_dotenv
import json
from models.state import State, Slide

load_dotenv()

def generate_presentation(state: State) -> State:
    """
    Presentation Generator Agent that parses the compiled research report
    and outputs a structured presentation consisting of 8-10 slides with layouts.
    """
    print("Presentation Generator: Generating presentation slides...")
    
    prompt = f"""
You are an expert Presentation Designer and Content Strategist. Your objective is to design a highly professional, cohesive, and visually compelling slide presentation (exactly 8 to 10 slides) summarizing the compiled research report.

Here is the Compiled Research Report:
{state.report}

Generate an elegant slide deck layout. Each slide must contain:
1. **title**: A concise, impactful title (under 8 words).
2. **content**: 3 to 5 clear, bulleted points. Keep each point brief (under 15 words) so it fits well on a visual slide. Avoid long paragraphs.
3. **speaker_notes**: 2-3 sentences of descriptive text detailing what a presenter should say when presenting this slide.
4. **layout**: Choose the most visually appropriate layout style for this slide's information:
   - "title": Only for the opening title slide (Slide 1).
   - "content": A standard vertical bullet point layout.
   - "split": A two-column comparative layout (ideal for comparing models, pros vs cons, or splitting technical content).
   - "highlights": A card-based dashboard layout (ideal for key metrics, takeaways, or distinct core pillars).
   - "conclusion": A centered final wrap-up layout (only for the last slide).

Ensure you use a balanced mix of layouts (e.g., at least one "split" and one "highlights" slide in addition to "content" slides to make the deck visual and engaging!).

Return ONLY a valid JSON object matching exactly this schema, with no markdown formatting, code block fences, or trailing notes.

{{
  "slides": [
    {{
      "title": "Title of Slide",
      "content": [
        "Key point 1",
        "Key point 2"
      ],
      "speaker_notes": "Detailed speech notes for the presenter.",
      "layout": "content"
    }}
  ]
}}
"""

    try:
        agent = create_agent(
            model="groq:llama-3.3-70b-versatile"
        )
        response = agent.invoke({"messages": prompt})
        content_str = response['messages'][-1].content
        
        # Clean response string of markdown fences if any
        clean_str = content_str.strip()
        if "```" in clean_str:
            # Try to extract the json block
            parts = clean_str.split("```")
            for part in parts:
                part_strip = part.strip()
                if part_strip.startswith("json"):
                    clean_str = part_strip[4:].strip()
                    break
                elif part_strip.startswith("{"):
                    clean_str = part_strip
                    break
        
        data = json.loads(clean_str)
        slides_data = data.get("slides", [])
        
        state.presentation = [
            Slide(
                title=s.get("title", ""),
                content=s.get("content", []),
                speaker_notes=s.get("speaker_notes", ""),
                layout=s.get("layout", "content")
            )
            for s in slides_data
        ]
        print(f"Presentation Generator: Successfully generated {len(state.presentation)} slides.")
        
    except Exception as e:
        print(f"Presentation Generator: Error generating presentation: {e}")
        # Build a basic fallback presentation using the tasks
        fallback_slides = [
            Slide(
                title=state.query,
                content=["Comprehensive AI Agentic Research Report", "Prepared by Investigo"],
                speaker_notes=f"Welcome to the presentation for {state.query}.",
                layout="title"
            )
        ]
        # Create a slide for each task (limit to 7) + conclusion
        for idx, task in enumerate(state.tasks[:7]):
            fallback_slides.append(
                Slide(
                    title=task,
                    content=[f"Detailed exploration of {task}", "See compiled dossier for complete references"],
                    speaker_notes=f"Let's look at the subtopic: {task}.",
                    layout="content"
                )
            )
        fallback_slides.append(
            Slide(
                title="Conclusion",
                content=["Research completed successfully", "References and data compiled in report"],
                speaker_notes="This concludes our research review.",
                layout="conclusion"
            )
        )
        state.presentation = fallback_slides
        print("Presentation Generator: Created fallback presentation due to error.")
        
    return state
