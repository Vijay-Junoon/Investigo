from pydantic import BaseModel, Field




class Evidence(BaseModel):
  task: str = ""
  title: str = ""
  url: str = ""
  content: str = ""
  score: float = 0.0

class NormalizedEvidence(BaseModel):
  task: str= ""
  summary: str = ""
  keypoints: list = Field(default_factory=list)

class State(BaseModel):
  query: str = ""
  tasks: list[str] = Field(default_factory=list)
  evidence: list[Evidence] = Field(default_factory=list)
  normalized_evidence: list[NormalizedEvidence] = Field(default_factory=list)
  report: str = ""
  status: str = "idle" # idle, planning, searching, normalizing, compiling, completed, failed
  logs: list[str] = Field(default_factory=list)
  progress: float = 0.0 # 0.0 to 100.0