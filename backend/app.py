# backend/app.py
"""
Ghost Machine Lab - local API server.

Three local APIs, no external network calls:
  POST /generate-image  prompt -> image (Stable Diffusion WebUI if running locally,
                        otherwise the built-in Pillow pipeline)
  POST /chat            offline chat through a local Ollama model
  GET  /audit-log       every prompt, reply and generation, read back from the CSV log

Run:  python app.py      (serves on http://127.0.0.1:5000)
"""

import base64
import csv
import os
import re
import time
from datetime import datetime, timezone

import requests
from flask import Flask, jsonify, request, send_from_directory

from pillow_engine import render_scene

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
IMAGE_FOLDER = os.path.join(BASE_DIR, "generated_images")
AUDIT_LOG = os.path.join(BASE_DIR, "audit_log.csv")
AUDIT_FIELDS = ["timestamp", "api", "engine", "prompt", "result", "latency_ms", "status"]

# Everything stays on this machine: both upstreams are loopback addresses.
SD_URL = os.environ.get("SD_URL", "http://127.0.0.1:7860/sdapi/v1/txt2img")
OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
OLLAMA_MODEL = os.environ.get("OLLAMA_MODEL", "llama3")
# "auto" tries Stable Diffusion first and falls back to Pillow; "pillow" or "sd" forces one.
IMAGE_ENGINE = os.environ.get("IMAGE_ENGINE", "auto").lower()

os.makedirs(IMAGE_FOLDER, exist_ok=True)

app = Flask(__name__)


# Only the local React dev server may call the API.
ALLOWED_ORIGINS = {"http://localhost:3000", "http://127.0.0.1:3000"}


@app.after_request
def add_cors_headers(response):
    origin = request.headers.get("Origin")
    if origin in ALLOWED_ORIGINS:
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Headers"] = "Content-Type"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, OPTIONS"
    return response


# ---------- audit log ----------

def write_audit(api, engine, prompt, result, latency_ms, status):
    new_file = not os.path.exists(AUDIT_LOG)
    with open(AUDIT_LOG, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=AUDIT_FIELDS)
        if new_file:
            writer.writeheader()
        writer.writerow({
            "timestamp": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "api": api,
            "engine": engine,
            "prompt": prompt,
            "result": result,
            "latency_ms": latency_ms,
            "status": status,
        })


def read_audit(limit=100):
    if not os.path.exists(AUDIT_LOG):
        return []
    with open(AUDIT_LOG, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    return rows[-limit:][::-1]  # newest first


def safe_filename(text):
    clean = re.sub(r"[^a-zA-Z0-9_-]", "_", text.strip())
    return clean[:50] or "image"


# ---------- API 1: prompt -> image ----------

def generate_with_sd(prompt, filepath):
    payload = {"prompt": prompt, "steps": 20, "cfg_scale": 7,
               "width": 512, "height": 512, "sampler_index": "Euler"}
    response = requests.post(SD_URL, json=payload, timeout=120)
    response.raise_for_status()
    image_b64 = response.json()["images"][0]
    if image_b64.startswith("data:image"):
        image_b64 = image_b64.split(",", 1)[1]
    with open(filepath, "wb") as f:
        f.write(base64.b64decode(image_b64))


@app.route("/generate-image", methods=["POST"])
def generate_image():
    data = request.get_json(silent=True) or {}
    prompt = str(data.get("prompt", "")).strip()
    if not prompt:
        return jsonify({"error": "Missing or empty prompt"}), 400
    if len(prompt) > 1000:
        return jsonify({"error": "Prompt is too long (1000 characters max)"}), 400

    start = time.perf_counter()
    stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
    engine = None

    if IMAGE_ENGINE in ("auto", "sd"):
        filename = f"sd_{stamp}_{safe_filename(prompt)}.png"
        try:
            generate_with_sd(prompt, os.path.join(IMAGE_FOLDER, filename))
            engine = "stable-diffusion"
        except Exception as e:
            print("Stable Diffusion unavailable:", e)
            if IMAGE_ENGINE == "sd":
                latency = round((time.perf_counter() - start) * 1000)
                write_audit("generate-image", "stable-diffusion", prompt, str(e), latency, "error")
                return jsonify({"error": f"Stable Diffusion error: {e}"}), 502

    if engine is None:
        filename = f"pil_{stamp}_{safe_filename(prompt)}.png"
        render_scene(prompt).save(os.path.join(IMAGE_FOLDER, filename))
        engine = "pillow"

    latency = round((time.perf_counter() - start) * 1000)
    write_audit("generate-image", engine, prompt, filename, latency, "ok")
    print(f"Image saved: {filename} ({engine}, {latency} ms)")
    return jsonify({
        "image_url": f"/generated_images/{filename}",
        "engine": engine,
        "latency_ms": latency,
    }), 200


@app.route("/generated_images/<path:filename>")
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)


# ---------- API 2: offline chat ----------

@app.route("/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    messages = data.get("messages")
    if not isinstance(messages, list) or not messages:
        return jsonify({"error": "Send a non-empty 'messages' list"}), 400
    messages = [
        {"role": m.get("role", "user"), "content": str(m.get("content", ""))}
        for m in messages if isinstance(m, dict)
    ][-20:]  # keep the context window small
    prompt = messages[-1]["content"]
    model = data.get("model") or OLLAMA_MODEL

    start = time.perf_counter()
    try:
        response = requests.post(
            f"{OLLAMA_URL}/api/chat",
            json={"model": model, "messages": messages, "stream": False},
            timeout=300,
        )
        response.raise_for_status()
        reply = response.json()["message"]["content"]
    except Exception as e:
        latency = round((time.perf_counter() - start) * 1000)
        write_audit("chat", f"ollama:{model}", prompt, str(e), latency, "error")
        return jsonify({
            "error": "Could not reach the local Ollama model. "
                     f"Start Ollama and run 'ollama pull {model}'. ({e})"
        }), 502

    latency = round((time.perf_counter() - start) * 1000)
    write_audit("chat", f"ollama:{model}", prompt, reply, latency, "ok")
    return jsonify({"reply": reply, "model": model, "latency_ms": latency}), 200


# ---------- API 3: audit log ----------

@app.route("/audit-log", methods=["GET"])
def audit_log():
    try:
        limit = max(1, min(int(request.args.get("limit", 100)), 1000))
    except ValueError:
        limit = 100
    return jsonify({"entries": read_audit(limit)}), 200


@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok", "image_engine": IMAGE_ENGINE, "chat_model": OLLAMA_MODEL})


if __name__ == "__main__":
    # Bind to loopback only so nothing outside this host can reach the API.
    app.run(host="127.0.0.1", port=5000, debug=os.environ.get("FLASK_DEBUG") == "1")
