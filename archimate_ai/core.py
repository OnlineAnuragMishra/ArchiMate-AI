"""Semantic reference-pattern retrieval and transparent infrastructure estimates."""
from __future__ import annotations
import math,os
from typing import Any
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from .semantic import SemanticIndex

PATTERNS=[
{"id":"PAT-001","name":"Virtualization cluster","text":"General purpose virtual machines, shared compute cluster, memory capacity, high availability, shared block storage, redundant network fabrics, backup integration.","considerations":["Validate CPU and memory overcommit against measured utilization.","Confirm host failure capacity and cluster admission-control policy.","Validate datastore latency, multipathing, and storage protocol design."]},
{"id":"PAT-002","name":"GPU and AI compute platform","text":"GPU accelerated AI training and inference nodes, high throughput east west networking, parallel storage, scheduler integration, power and cooling constraints.","considerations":["Validate GPU model, interconnect, driver, firmware, and framework compatibility.","Measure dataset throughput and checkpoint requirements.","Confirm rack power, cooling, and fabric bandwidth with vendors."]},
{"id":"PAT-003","name":"Hybrid edge platform","text":"Distributed edge locations, compact compute, local storage, centralized management, intermittent connectivity, remote operations and security.","considerations":["Define disconnected-operation requirements and recovery procedures.","Validate remote management, identity, patching, and observability.","Design bandwidth-aware replication and local data retention."]},
{"id":"PAT-004","name":"Data protection and recovery","text":"Backup repository, immutable copies, replication, recovery testing, retention policy, RPO RTO, isolated recovery environment.","considerations":["Translate business RPO and RTO into measurable service objectives.","Validate immutability, access separation, retention, and capacity growth.","Test application-consistent restore and recovery orchestration."]}]

class PatternIndex:
 def __init__(self):
  self.vectorizer=TfidfVectorizer(stop_words="english",ngram_range=(1,2))
  self.matrix=self.vectorizer.fit_transform([p["text"] for p in PATTERNS]);self.semantic=None
  if os.getenv("RETRIEVAL_MODE","semantic").lower()=="semantic":
   try:
    self.semantic=SemanticIndex([(p["text"],p["id"],i) for i,p in enumerate(PATTERNS)],
      "archimate_patterns",persist_dir=os.getenv("CHROMA_PERSIST_DIR",".chroma"))
   except Exception:self.semantic=None
 def search(self,query,top_k=3):
  if self.semantic:
   try:
    found=self.semantic.search(query,top_k);by_id={p["id"]:p for p in PATTERNS}
    return [{**by_id[x["source"]],"similarity":x["score"]} for x in found if x["source"] in by_id]
   except Exception:pass
  scores=cosine_similarity(self.vectorizer.transform([query]),self.matrix).ravel()
  order=np.argsort(scores)[::-1][:max(1,min(top_k,len(PATTERNS)))]
  return [{**PATTERNS[int(i)],"similarity":round(float(scores[i]),4)} for i in order if scores[i]>0]

_index=PatternIndex()

def create_draft(workload:str,vm_count:int=0,vcpu_per_vm:int=4,ram_gb_per_vm:int=16,data_tb:float=0,
 growth_percent:float=30,host_vcpu_capacity:int=96,host_ram_gb:int=512,usable_efficiency:float=.75,
 target_utilization:float=.8,n_plus_one:bool=True)->dict[str,Any]:
 if not workload.strip():raise ValueError("Workload description must not be empty.")
 if min(vm_count,vcpu_per_vm,ram_gb_per_vm,host_vcpu_capacity,host_ram_gb)<0 or not host_vcpu_capacity or not host_ram_gb:
  raise ValueError("Resource counts must be non-negative and host capacities positive.")
 if data_tb<0 or growth_percent<0 or not 0<usable_efficiency<=1 or not 0<target_utilization<=1:
  raise ValueError("Storage inputs are outside supported ranges.")
 total_vcpu=vm_count*vcpu_per_vm;total_ram=vm_count*ram_gb_per_vm
 base=max(math.ceil(total_vcpu/host_vcpu_capacity) if total_vcpu else 0,
          math.ceil(total_ram/host_ram_gb) if total_ram else 0)
 usable=data_tb*(1+growth_percent/100);raw=usable/(usable_efficiency*target_utilization) if usable else 0
 missing=[]
 if not vm_count:missing.append("VM or workload instance count")
 if not data_tb:missing.append("Current data footprint and growth profile")
 missing.extend(["Measured peak CPU and memory utilization","Workload IOPS, throughput, and latency targets",
 "Availability, failure-domain, RPO, and RTO requirements","Network bandwidth and oversubscription targets"])
 return {"workload":workload.strip(),"retrieved_patterns":_index.search(workload,3),
 "draft_compute":{"total_vcpu":total_vcpu,"total_ram_gb":total_ram,"estimated_host_count":base+(1 if n_plus_one and base else 0),
 "assumptions":{"host_vcpu_capacity":host_vcpu_capacity,"host_ram_gb":host_ram_gb,"n_plus_one_reserve":n_plus_one}},
 "draft_storage":{"usable_capacity_with_growth_tb":round(usable,2),"illustrative_raw_capacity_tb":round(raw,2),
 "assumptions":{"growth_percent":growth_percent,"usable_efficiency":usable_efficiency,"target_utilization":target_utilization}},
 "network_considerations":["Use redundant network paths and switches where availability requires it.","Size east-west and north-south bandwidth from measured workload traffic.","Validate MTU, VLAN/VRF segmentation, QoS, and oversubscription."],
 "data_protection_considerations":["Define application-consistent backup scope and retention.","Map business RPO/RTO to backup, replication, and recovery design.","Include immutable or isolated recovery copies where risk assessment requires them.","Schedule restore and disaster-recovery testing."],
 "missing_inputs":missing,"human_architect_review_required":True,
 "disclaimer":"Illustrative planning output only. Not a validated vendor configuration, bill of materials, or production sizing recommendation."}
