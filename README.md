[Blue and White Modern Artificial Intelligence Presentation.pdf](https://github.com/user-attachments/files/31854609/Blue.and.White.Modern.Artificial.Intelligence.Presentation.pdf)# Ghost Machine Lab

**Secure offline full-stack AI system for prompt-to-image processing and private LLM conversations.**

Built as an air-gapped AI workstation for environments where cloud LLMs and image APIs are not an option for classified research. Here, all inference runs locally with no prompt, or artifact ever leaves the host.

## What it does

- **Prompt-to-image**: Flask backend uses Python Pillow to generate images from natural-language prompts in **under 1.2 seconds** per request
- **Offline chat**: Integrated **Ollama** chatbot for local LLM conversations — validated across **200+ interactions**
- **Auditability**: Every prompt and generation logged to CSV for offline review and compliance auditing
- **Local API layer**: 3 internal APIs handle image generation, chat, and audit logging with no external network calls

## Architecture
┌─────────────┐ ┌──────────────────┐ ┌────────────────┐
│ React │───▶ │ Flask backend │───▶ │ Python Pillow │
│ frontend │ │ (3 local APIs) │ │ image pipeline │
└─────────────┘ └──────────────────┘ └────────────────┘
│
├──▶ Ollama (local LLM)
└──▶ CSV audit log

- `frontend/` — React UI for prompt entry, image display, and chat
- `backend/` — Flask API server, Pillow image generation, CSV audit writer
- `privateGPT/` — Local Ollama integration for offline LLM conversations

## Tech stack

Python · Flask · Pillow · React · Ollama · CSV audit logging

## Results

- < 1.2s average prompt-to-image latency (local hardware)
- 100+ images generated and logged during testing
- 200+ offline chat interactions validated
- Zero external API calls — fully air-gap compatible

## Getting started

**Backend**

```bash
cd backend
pip install -r requirements.txt
python app.py
```

**Frontend**

```bash
cd frontend
npm install
npm start
```

**Ollama** (requires local Ollama install)

```bash
ollama pull llama3
cd privateGPT
python chat.py
```

## Context

Built June–August 2025 as part of independent cybersecurity + AI research at Virginia Tech. Designed to demonstrate that useful generative AI workflows can run entirely on-prem for security-restricted environments.

## Presentation

📊 [Live version (Canva)](https://canva.link/h973j7v6gnzsvcu)
📄 [PDF version](./Ghost_Machine_Lab_Presentation)

Architecture, security design decisions, and a walkthrough of the prompt-to-image + offline chat workflows.

## Author

**Jada-Ane Larkin** — Cybersecurity Management and Analytics, Virginia Tech '27
[LinkedIn](https://www.linkedin.com/in/jada-ane-larkin)
