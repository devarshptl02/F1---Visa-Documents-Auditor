# 🔒 F-1 Visa Documents Auditor (Local Multi-Agent AI Copilot)

> 🚧 **Status: Active Work in Progress (MVP v0.1)**  
> This repository is an **ongoing project**. The core offline **Extractor + Rejection-Risk Auditor** pipeline is live right now, and additional agents, form automation, and Docker deployment are actively being built and added in upcoming updates.

A **100% private, offline AI copilot** for high-paperwork immigration workflows. Drop raw F-1 visa PDFs (Passport, University Admit/I-20, Bank Statement) into a local web interface to extract strict structured JSON and automatically catch rejection risks—**with zero client data ever leaving your machine.**

---

## ✨ What Works Right Now (v0.1 MVP)
* **🔒 100% Air-Gapped Local Processing:** Runs completely offline using local OCR and local LLMs—no cloud APIs and no external CDNs.
* **📄 Local PDF & Scan OCR:** Reads digital PDFs via **PyMuPDF** with automatic **RapidOCR** fallback for scanned image documents.
* **🤖 2-Agent LangGraph Pipeline:**
  1. **Extractor Agent:** Pulls strict, schema-validated JSON fields (`PassportData`, `AdmitData`, `BankData`) using **Pydantic** + **Qwen 3.5**.
  2. **Auditor Agent:** Cross-checks documents using deterministic Python rules + local LLM reasoning to flag:
     * Passport expiring in under 6 months
     * Name spelling mismatches across documents
     * Financial shortfalls (bank balance vs. I-20 estimated cost)
* **💻 Local Drag-and-Drop Web UI:** Clean FastAPI + offline dark-mode frontend for instant uploads and visual Red-Flag alerts.

---

## 🛠️ Tech Stack
* **Local Reasoning LLM:** `qwen3.5:9b` via **Ollama**
* **Agent Orchestration & Validation:** **LangGraph**, **LangChain-Ollama**, **Pydantic**
* **Local OCR & PDF Parsing:** **PyMuPDF**, **RapidOCR**
* **Backend & UI:** **FastAPI**, **Uvicorn**, Vanilla HTML/CSS/JS (Zero external dependencies)

---

## 🚀 Quick Start (Run Locally)

### 1. Prerequisites
Install [Ollama](https://ollama.com/) and pull the local reasoning model:
```bash
ollama pull qwen3.5:9b
```

### 2. Clone & Install
```bash
git clone [https://github.com/devarshptl02/F1---Visa-Documents-Auditor.git](https://github.com/devarshptl02/F1---Visa-Documents-Auditor.git)
cd F1---Visa-Documents-Auditor

python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install fastapi uvicorn python-multipart langgraph langchain-ollama pydantic pymupdf rapidocr-onnxruntime fpdf2
```

### 3. Generate Mock Test Docs & Run
```bash
python create_mock_docs.py
uvicorn app.main:app --reload
```
Open **`http://127.0.0.1:8000`** in your browser and upload the 3 mock PDFs from `sample_docs/` (you can even turn off Wi-Fi to verify 100% offline execution).

---

## 🗺️ Roadmap (Upcoming Updates)
More modules and agents are actively in development and will be added over time:

- [x] **v0.1:** Local OCR + 2-Agent LangGraph pipeline (Extractor & Auditor) + Offline Web UI
- [ ] **v0.2:** Multi-format date parsing (`DD/MM/YYYY`, etc.), auto INR-to-USD currency conversion, and faster inference optimization
- [ ] **v0.3 — Strategist Agent:** Instant profile-to-checklist engine for custom visa requirements
- [ ] **v0.4 — Form-Filler Agent:** 1-click auto-filled DS-160 drafts and compiled submission PDF packets
- [ ] **v0.5 — Chaser Agent:** Privacy-safe missing/blurry document reminders ("Local Brain, Safe Messenger")
- [ ] **v1.0 — Enterprise Box:** 1-command **Docker** deployment for plug-and-play office hardware
