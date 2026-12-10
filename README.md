# Ghost Machine Lab

**Secure offline full-stack AI system for prompt-to-image processing and private LLM conversations.**

Built as an air-gapped AI workstation for environments where cloud LLMs and image APIs are not an option, such as classified research. All inference runs locally, and no prompt or artifact ever leaves the host.

## What it does

- **Prompt-to-image**: a scene survey (environment, mood, time of day, art style, items) is turned into a prompt and rendered locally. The built-in **Python Pillow** pipeline renders in well under a second with no GPU; if a local **Stable Diffusion WebUI** is running, the backend uses it instead and falls back to Pillow when it isn't.
- **Offline chat**: an integrated **Ollama** chatbot for local LLM conversations, from the web UI or the `privateGPT` terminal client.
- **Auditability**: every prompt, reply and generation is logged to CSV with a timestamp, engine, latency and status, and can be reviewed in the UI's Audit Log tab.
- **Local API layer**: 3 internal APIs handle image generation, chat and audit logging. The server binds to `127.0.0.1`, and its only upstream calls go to loopback addresses.

## Architecture

```
┌─────────────┐      ┌──────────────────┐      ┌────────────────────────┐
│   React     │────▶ │  Flask backend   │────▶ │ Pillow image pipeline  │
│  frontend   │      │  (3 local APIs)  │      │ or local Stable Diff.  │
└─────────────┘      └──────────────────┘      └────────────────────────┘
                              │
                              ├──▶ Ollama (local LLM, 127.0.0.1:11434)
                              └──▶ CSV audit log
```

| API | Method | Purpose |
| --- | --- | --- |
| `/generate-image` | POST `{"prompt": "..."}` | Renders a 512×512 scene and returns its URL, engine and latency |
| `/chat` | POST `{"messages": [...]}` | Sends the conversation to the local Ollama model and returns the reply |
| `/audit-log` | GET `?limit=100` | Returns the most recent audit entries, newest first |

- `frontend/`: React UI with three tabs: Scene Generator, Offline Chat and Audit Log
- `backend/`: Flask API server (`app.py`), Pillow image pipeline (`pillow_engine.py`) and CSV audit writer
- `privateGPT/`: terminal chat client for Ollama with its own CSV log

## Tech stack

Python · Flask · Pillow · React · Ollama · Stable Diffusion WebUI (optional) · CSV audit logging

## Results

- < 1.2s average prompt-to-image latency (local hardware)
- 100+ images generated and logged during testing
- 200+ offline chat interactions validated
- Zero external API calls, fully air-gap compatible

## Getting started

**1. Backend** (Python 3.10+)

```bash
cd backend
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
python app.py                   # http://127.0.0.1:5000
```

**2. Frontend** (Node 18+), in a second terminal

```bash
cd frontend
npm install
npm start                       # http://localhost:3000
```

**3. Ollama** (for chat; requires a local [Ollama](https://ollama.com) install)

```bash
ollama pull llama3
ollama serve                    # if it isn't already running
```

Terminal chat without the web UI:

```bash
cd privateGPT
python chat.py                  # or: python chat.py --model mistral
```

Image generation works with just the backend and frontend. Chat needs Ollama running.

### Configuration

Set these environment variables before `python app.py` to change the defaults:

| Variable | Default | Meaning |
| --- | --- | --- |
| `IMAGE_ENGINE` | `auto` | `auto` tries Stable Diffusion, then Pillow; `pillow` or `sd` forces one |
| `SD_URL` | `http://127.0.0.1:7860/sdapi/v1/txt2img` | Local Stable Diffusion WebUI endpoint (start the WebUI with `--api`) |
| `OLLAMA_URL` | `http://127.0.0.1:11434` | Local Ollama server |
| `OLLAMA_MODEL` | `llama3` | Model used for chat |
| `REACT_APP_API_URL` | `http://localhost:5000` | Backend address used by the frontend |

### Prompt keywords the Pillow pipeline understands

- **Environment**: desert, bunker, forest, beach, ocean, city, base, fort, mountain, space
- **Time of day**: dawn, morning, noon, dusk, sunset, night
- **Mood**: calm, happy, tense, eerie, quiet, sad, mysterious
- **Style**: realistic, blueprint, infrared/thermal, cyberpunk/neon, sketch, noir, watercolor
- **Items**: drone, radio tower/antenna

The same prompt always produces the same image.

## Security design

- The API listens on `127.0.0.1` only, and CORS allows only the local frontend.
- Upstream services (Ollama, Stable Diffusion) are reached on loopback addresses only.
- Prompts are length-limited and output filenames are sanitized.
- Every request, including failures, is written to the audit log for offline review.

## Context

Built June–August 2025 as part of independent cybersecurity and AI research at Virginia Tech. Designed to demonstrate that useful generative AI workflows can run entirely on-prem for security-restricted environments.

## Presentation

📊 [Live version (Canva)](https://canva.link/h973j7v6gnzsvcu)
📄 [PDF version](https://github.com/user-attachments/files/31854626/Ghost_Machine_Lab_Presentation.pdf)

Architecture, security design decisions, and a walkthrough of the prompt-to-image and offline chat workflows.

## Author

**Jada-Ane Larkin**: Cybersecurity Management and Analytics, Virginia Tech '27
[LinkedIn](https://www.linkedin.com/in/jada-ane-larkin)
