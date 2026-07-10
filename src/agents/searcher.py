from tavily import TavilyClient
from dotenv import load_dotenv
import os
import json
from models.state import State, Evidence
from concurrent.futures import ThreadPoolExecutor

load_dotenv()

TAVILY_API_KEY = os.environ['TAVILY_API_KEY']

client = TavilyClient(api_key = TAVILY_API_KEY)

def make_request(task_name):
  """
  Fetches search results from Tavily for a specific task query.
  Uses a local, thread-safe list to compile and return results.
  """
  search_query = f"{task_name} + "
  local_evidence = []
  try:
    response = client.search(
      query=search_query,
      max_results=5
    )
    results = response.get('results', [])
    for result in results:
      score = result.get('score', 0.0)
      if score > 0.7:
        local_evidence.append({
          'task': task_name,  # Bind with the clean, original task name
          'title': result.get('title', ''),
          'url': result.get('url', ''),
          'content': result.get('content', ''),
          'score': score
        })
  except Exception as e:
    print(f"Error searching for '{task_name}': {e}")
  return local_evidence

def search(state: State) -> State:
  tasks = state.tasks
  
  print(f"Searcher: Executing searches for {len(tasks)} tasks...")
  with ThreadPoolExecutor() as executor:
    results = list(executor.map(make_request, tasks))
    
  # Combine results from all threads into a single list
  flat_evidence = []
  for local_list in results:
    flat_evidence.extend(local_list)
    
  # Convert dictionaries to Evidence models
  state.evidence = [Evidence(**e) for e in flat_evidence]
  
  print(f"Searcher: Collected {len(state.evidence)} evidence items.")
  
  with open("evidence.json", "w") as fp:
    json.dump([item.model_dump() for item in state.evidence], fp, indent=2)
    
  return state
