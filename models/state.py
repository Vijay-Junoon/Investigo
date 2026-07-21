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

class Slide(BaseModel):
  title: str = ""
  content: list[str] = Field(default_factory=list)
  speaker_notes: str = ""
  layout: str = "content" # title, content, split, highlights, conclusion

class State(BaseModel):
  project_id: str = ""
  query: str = ""
  tasks: list[str] = Field(default_factory=list)
  evidence: list[Evidence] = Field(default_factory=list)
  normalized_evidence: list[NormalizedEvidence] = Field(default_factory=list)
  report: str = ""
  presentation: list[Slide] = Field(default_factory=list)
  status: str = "idle" # idle, planning, searching, normalizing, compiling, completed, failed
  logs: list[str] = Field(default_factory=list)
  progress: float = 0.0 # 0.0 to 100.0