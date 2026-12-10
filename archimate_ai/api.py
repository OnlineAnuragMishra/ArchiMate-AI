from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from archimate_ai.core import create_draft

app=FastAPI(title="ArchiMate-AI API",version="0.1.0",description="Synthetic reference-pattern infrastructure design assistant.")

class DesignRequest(BaseModel):
    workload: str=Field(min_length=5,max_length=3000)
    vm_count: int=Field(default=0,ge=0,le=100000)
    vcpu_per_vm: int=Field(default=4,ge=0,le=256)
    ram_gb_per_vm: int=Field(default=16,ge=0,le=4096)
    data_tb: float=Field(default=0,ge=0,le=1000000)
    growth_percent: float=Field(default=30,ge=0,le=1000)

@app.get("/health")
def health():
    return {"status":"ok"}

@app.post("/design")
def design(request: DesignRequest):
    try:
        return create_draft(**request.model_dump())
    except ValueError as exc:
        raise HTTPException(status_code=400,detail=str(exc)) from exc
