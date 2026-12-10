import os
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel,Field
from dotenv import load_dotenv
from openai import OpenAI
from archimate_ai.core import create_draft
load_dotenv()
app=FastAPI(title="ArchiMate-AI API",version="0.2.0",description="Semantic reference-pattern infrastructure design assistant.")
class DesignRequest(BaseModel):
 workload:str=Field(min_length=5,max_length=3000)
 vm_count:int=Field(default=0,ge=0,le=100000)
 vcpu_per_vm:int=Field(default=4,ge=0,le=256)
 ram_gb_per_vm:int=Field(default=16,ge=0,le=4096)
 data_tb:float=Field(default=0,ge=0,le=1000000)
 growth_percent:float=Field(default=30,ge=0,le=1000)
@app.get("/health")
def health():return {"status":"ok"}
@app.post("/design")
def design(request:DesignRequest):
 try:result=create_draft(**request.model_dump())
 except ValueError as exc:raise HTTPException(status_code=400,detail=str(exc)) from exc
 if os.getenv("LLM_API_KEY") and result["retrieved_patterns"]:
  try:
   client=OpenAI(api_key=os.environ["LLM_API_KEY"],base_url=os.getenv("LLM_BASE_URL") or None)
   evidence="\n".join(f"{p['name']}: {p['text']} | Considerations: {'; '.join(p['considerations'])}" for p in result["retrieved_patterns"])
   response=client.chat.completions.create(model=os.getenv("LLM_MODEL","gpt-4o-mini"),temperature=0,
    messages=[{"role":"system","content":"Draft an infrastructure design narrative using only the supplied reference patterns and provided calculation output. Clearly label assumptions and missing inputs. Do not invent vendor specifications, compatibility claims, or final BOM recommendations. Require architect validation."},
    {"role":"user","content":f"Workload: {request.workload}\nCalculated draft: {result['draft_compute']} {result['draft_storage']}\nRetrieved patterns:\n{evidence}"}])
   result["llm_design_narrative"]=response.choices[0].message.content
  except Exception as exc:result["llm_warning"]=f"LLM unavailable ({type(exc).__name__}); structured draft retained."
 return result
