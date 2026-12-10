#!/usr/bin/env python3
"""
privateGPT - offline terminal chat with a local Ollama model.

Nothing leaves this machine: requests go only to the Ollama server on
localhost. Every exchange is appended to chat_log.csv for later review.

Usage:
    ollama pull llama3
    python chat.py                 # uses llama3
    python chat.py --model mistral

Commands inside the chat:  /reset  clears the conversation,  /quit  exits.
"""

import argparse
import csv
import os
import sys
import time
from datetime import datetime, timezone

import requests

OLLAMA_URL = os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "chat_log.csv")
SYSTEM_PROMPT = (
    "You are Ghost Machine, an assistant running fully offline on a secured "
    "workstation. Be concise and accurate."
)


def log_exchange(model, prompt, reply, latency_ms):
    new_file = not os.path.exists(LOG_FILE)
    with open(LOG_FILE, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if new_file:
            writer.writerow(["timestamp", "model", "prompt", "reply", "latency_ms"])
        writer.writerow([datetime.now(timezone.utc).isoformat(timespec="seconds"),
                         model, prompt, reply, latency_ms])


def ask(model, messages):
    """Stream a reply from Ollama, printing tokens as they arrive."""
    import json
    reply = []
    with requests.post(f"{OLLAMA_URL}/api/chat",
                       json={"model": model, "messages": messages, "stream": True},
                       stream=True, timeout=300) as r:
        r.raise_for_status()
        for line in r.iter_lines():
            if not line:
                continue
            chunk = json.loads(line)
            piece = chunk.get("message", {}).get("content", "")
            reply.append(piece)
            print(piece, end="", flush=True)
            if chunk.get("done"):
                break
    print()
    return "".join(reply)


def main():
    parser = argparse.ArgumentParser(description="Offline chat with a local Ollama model")
    parser.add_argument("--model", default=os.environ.get("OLLAMA_MODEL", "llama3"))
    args = parser.parse_args()

    try:
        requests.get(f"{OLLAMA_URL}/api/tags", timeout=3).raise_for_status()
    except requests.RequestException:
        sys.exit(f"Ollama is not running at {OLLAMA_URL}. Start it with 'ollama serve'.")

    print(f"Ghost Machine privateGPT  |  model: {args.model}  |  offline")
    print("Type /reset to clear the conversation, /quit to exit.\n")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    while True:
        try:
            prompt = input("you > ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not prompt:
            continue
        if prompt == "/quit":
            break
        if prompt == "/reset":
            messages = messages[:1]
            print("(conversation cleared)\n")
            continue

        messages.append({"role": "user", "content": prompt})
        print("ghost > ", end="", flush=True)
        start = time.perf_counter()
        try:
            reply = ask(args.model, messages)
        except requests.RequestException as e:
            print(f"\n[error] {e}\n")
            messages.pop()
            continue
        latency = round((time.perf_counter() - start) * 1000)
        messages.append({"role": "assistant", "content": reply})
        log_exchange(args.model, prompt, reply, latency)
        print()


if __name__ == "__main__":
    main()
