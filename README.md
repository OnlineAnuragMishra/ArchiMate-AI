# ArchiMate-AI — Infrastructure Solution Design Assistant

ArchiMate-AI is a portfolio prototype that turns a structured workload brief into a draft infrastructure design. It retrieves relevant synthetic reference patterns with TF-IDF and applies transparent sizing heuristics to produce a starting-point compute, storage, network, and data-protection outline.

> This is an educational decision-support demo, not a vendor sizing tool, validated architecture, bill of materials, or production recommendation. All patterns and example data are synthetic.

## Features
- Structured workload intake through a CLI or FastAPI.
- Retrieval of similar reference architecture patterns.
- Transparent baseline calculations for compute and usable storage.
- Network, resilience, and data-protection considerations.
- Explicit assumptions, missing inputs, and human-review gates.
- Synthetic architecture catalogue and unit tests.

## Quick start
Python 3.10+:
```bash
git clone https://github.com/OnlineAnuragMishra/ArchiMate-AI.git
cd ArchiMate-AI
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m archimate_ai.cli --workload "Private virtualization cluster for 40 general purpose VMs" --vms 40 --vcpu-per-vm 4 --ram-gb-per-vm 16 --data-tb 20
uvicorn archimate_ai.api:app --reload
```
Open `http://127.0.0.1:8000/docs` and call `POST /design`.

## Sizing model (illustrative only)
- vCPU demand = VM count × vCPU per VM.
- RAM demand = VM count × RAM per VM.
- Host count = ceiling(total vCPU / assumed host vCPU capacity), then apply a configurable N+1 host reserve.
- Usable storage = stated data requirement × (1 + growth percentage).
- Raw storage estimate = usable target / (assumed usable efficiency × target utilization).

Defaults are generic assumptions for demonstrating the calculation, not hardware specifications. Replace them with workload measurements, vendor-supported limits, failure-domain requirements, and validated platform sizing before using any design.

## Tests
```bash
python -m unittest discover -s tests -v
```

## Responsible use
The generated output is a draft for an architect to review. It does not validate compatibility, performance, licensing, support matrices, rack/power/cooling, network oversubscription, backup RPO/RTO, or vendor-specific configuration. Do not present it as a final design or bill of materials. Never submit confidential customer data to this public demo.

## Roadmap
Semantic retrieval, vendor-document citations, constraint validation, cost modelling, architecture diagrams, and exportable design reports.
