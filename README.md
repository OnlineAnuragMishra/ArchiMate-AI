# ArchiMate-AI — Infrastructure Solution Design Assistant

ArchiMate-AI is a portfolio prototype that turns a structured workload brief into a draft infrastructure design. It retrieves relevant synthetic reference patterns with semantic embeddings (Sentence Transformers + ChromaDB), falls back to TF-IDF when semantic retrieval is unavailable, and applies transparent sizing heuristics to produce a starting-point compute, storage, network, and data-protection outline.

> Educational decision-support demo only. All patterns and example data are synthetic. It is not a vendor sizing tool, validated architecture, bill of materials, or production recommendation.

## Features
- Structured workload intake through a CLI or FastAPI.
- Semantic retrieval of reference architecture patterns with persistent ChromaDB storage.
- TF-IDF fallback if semantic retrieval cannot initialize or query.
- Transparent baseline calculations for compute and usable/raw storage.
- Network, resilience, and data-protection considerations.
- Explicit assumptions, missing inputs, and human-review gates.
- Optional LLM narrative generation grounded in retrieved patterns and calculation output.
- Synthetic architecture catalogue and unit tests.

## Quick start

Python 3.10+:

```bash
git clone https://github.com/OnlineAnuragMishra/ArchiMate-AI.git
cd ArchiMate-AI
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
python -m archimate_ai.cli --workload "Private virtualization cluster for 40 general purpose VMs" --vms 40 --vcpu-per-vm 4 --ram-gb-per-vm 16 --data-tb 20
uvicorn archimate_ai.api:app --reload
```

Open `http://127.0.0.1:8000/docs` and call `POST /design`.

## Configuration

- `RETRIEVAL_MODE=semantic` enables Sentence Transformers and ChromaDB. Set it to `tfidf` to force lexical fallback.
- `CHROMA_PERSIST_DIR=.chroma` controls the local persistent vector-store directory.
- `LLM_API_KEY`, `LLM_MODEL`, and `LLM_BASE_URL` configure optional OpenAI-compatible narrative generation. The LLM is optional; do not commit secrets.

The first semantic run may download the embedding model. If that fails, the application falls back to TF-IDF retrieval.

## Sizing model (illustrative only)
- vCPU demand = VM count × vCPU per VM.
- RAM demand = VM count × RAM per VM.
- Host count = the larger of the CPU- and RAM-based host estimates, plus a configurable N+1 host reserve.
- Usable storage = stated data requirement × (1 + growth percentage).
- Raw storage estimate = usable target / (assumed usable efficiency × target utilization).

Defaults are generic assumptions for demonstrating the calculation, not hardware specifications. Replace them with workload measurements, vendor-supported limits, failure-domain requirements, and validated platform sizing before using any design.

## Tests

```bash
python -m unittest discover -s tests -v
```

GitHub Actions runs the same unit-test suite on pushes and pull requests to `main`.

## Responsible use
The generated output is a draft for an architect to review. It does not validate compatibility, performance, licensing, support matrices, rack/power/cooling, network oversubscription, backup RPO/RTO, or vendor-specific configuration. Do not present it as a final design or bill of materials. Never submit confidential customer data to this public demo.

## Roadmap
Vendor-document citations, constraint validation, cost modelling, architecture diagrams, and exportable design reports.
