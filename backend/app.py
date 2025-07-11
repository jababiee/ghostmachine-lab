from flask_cors import CORS
from flask import Flask, request, jsonify, send_from_directory
import csv
import requests
import base64
import os

app = Flask(__name__)
CORS(app)

# Create folder to save images
if not os.path.exists('generated_images'):
    os.makedirs('generated_images')

# API to handle form input and generate image
@app.route('/generate-image', methods=['POST'])
def generate_image():
    data = request.json
    color = data.get('color', '')
    animal = data.get('animal', '')
    place = data.get('place', '')

    prompt = f"A photo of a {color} {animal} at the {place}"

    # Call Stable Diffusion
    sd_api_url = "http://127.0.0.1:7860/sdapi/v1/txt2img"
    payload = {
        "prompt": prompt,
        "steps": 20,
        "cfg_scale": 7,
        "width": 512,
        "height": 512,
        "sampler_index": "Euler"
    }
    response = requests.post(sd_api_url, json=payload)
    if response.status_code != 200:
        return jsonify({"error": "Failed to generate image"}), 500

    result = response.json()
    img_base64 = result['images'][0]

    # Decode and save image
    img_data = base64.b64decode(img_base64.split(",", 1)[-1])
    filename = f"sd_{color}_{animal}_{place}.png"
    filepath = os.path.join('generated_images', filename)
    with open(filepath, 'wb') as f:
        f.write(img_data)

    # Save responses to CSV
    with open('survey_responses.csv', 'a', newline='') as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow([color, animal, place])

    return jsonify({"image_url": f"/generated_images/{filename}"}), 200

# Serve the image back to React frontend
@app.route('/generated_images/<filename>')
def serve_image(filename):
    return send_from_directory('generated_images', filename)

if __name__ == '__main__':
    app.run(debug=True)
