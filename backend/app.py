# backend/app.py

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
import os, re, base64, csv, requests

app = Flask(__name__)
CORS(app)

# Image output directory
IMAGE_FOLDER = "generated_images"
os.makedirs(IMAGE_FOLDER, exist_ok=True)

# Sanitize filenames to be filesystem-safe
def safe_filename(text):
    clean = re.sub(r'[^a-zA-Z0-9_-]', '_', text.strip())
    return clean[:50] or "image"

@app.route("/generate-image", methods=["POST"])
def generate_image():
    # Get JSON payload from frontend
    data = request.get_json()
    prompt = data.get("prompt", "").strip()

    if not prompt:
        return jsonify({"error": "Missing or empty prompt"}), 400

    print("📡 Prompt received:", prompt)

    # Payload for Stable Diffusion API (WebUI must be running locally)
    sd_url = "http://127.0.0.1:7860/sdapi/v1/txt2img"
    payload = {
        "prompt": prompt,
        "steps": 20,
        "cfg_scale": 7,
        "width": 512,
        "height": 512,
        "sampler_index": "Euler"
    }

    try:
        # Send request to Stable Diffusion
        response = requests.post(sd_url, json=payload)
        response.raise_for_status()
        result = response.json()
        image_base64 = result["images"][0]
    except Exception as e:
        print("❌ Error generating image:", str(e))
        return jsonify({"error": f"SD API error: {str(e)}"}), 500

    # Remove "data:image/png;base64," prefix if present
    if image_base64.startswith("data:image"):
        image_base64 = image_base64.split(",", 1)[1]

    # Generate filename
    filename = f"sd_{safe_filename(prompt)}.png"
    filepath = os.path.join(IMAGE_FOLDER, filename)

    # Decode and save image file
    try:
        with open(filepath, "wb") as f:
            f.write(base64.b64decode(image_base64))
    except Exception as e:
        print("❌ Error saving image file:", str(e))
        return jsonify({"error": "Failed to save image"}), 500

    # Log prompt to CSV
    with open("survey_log.csv", "a", newline="") as log:
        writer = csv.writer(log)
        writer.writerow([prompt])

    print("✅ Image saved as:", filename)

    # Return the URL path to frontend
    return jsonify({"image_url": f"/generated_images/{filename}"}), 200

# Route for frontend to access generated image
@app.route("/generated_images/<path:filename>")
def serve_image(filename):
    return send_from_directory(IMAGE_FOLDER, filename)

if __name__ == "__main__":
    app.run(debug=True)
                