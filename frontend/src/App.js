// src/App.js
import React, { useState } from "react";
import "./App.css";

export default function App() {
  // React state for form answers, loading spinner, error display, and generated image
  const [answers, setAnswers] = useState({
    scene: "",
    mood: "",
    timeOfDay: "",
    style: "",
    details: "",
  });
  const [loading, setLoading] = useState(false);
  const [imageUrl, setImageUrl] = useState(null);
  const [error, setError] = useState(null);

  // Handles form input changes
  const handleChange = (e) => {
    const { name, value } = e.target;
    setAnswers((prev) => ({ ...prev, [name]: value }));
  };

  // Build prompt string from user inputs
  const buildPrompt = () => {
    const { scene, mood, timeOfDay, style, details } = answers;
    const parts = [];

    if (scene.trim()) parts.push(scene.trim());
    if (mood.trim()) parts.push(`with a ${mood.trim()} mood`);
    if (timeOfDay.trim()) parts.push(`during ${timeOfDay.trim()}`);
    if (style.trim()) parts.push(`in a ${style.trim()} style`);
    if (details.trim()) parts.push(`featuring ${details.trim()}`);

    const prompt = parts.join(", ");
    return prompt.length > 0 ? prompt + "." : "";
  };

  // Called when user clicks "Generate Intelligence Image"
  const handleSubmit = async (e) => {
    e.preventDefault();
    setError(null);
    setImageUrl(null);
    setLoading(true);

    const prompt = buildPrompt();
    console.log("🧠 Final Prompt:", prompt);

    // Prevent sending empty prompts to backend
    if (!prompt || prompt.trim() === "," || prompt.trim() === ",,") {
      setError("Prompt cannot be empty.");
      setLoading(false);
      return;
    }

    try {
      const response = await fetch("http://localhost:5000/generate-image", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ prompt }),
      });

      if (!response.ok) throw new Error("Server error: " + response.statusText);

      const data = await response.json();
      if (data.image_url) {
        // Prepend server address to image path
        setImageUrl("http://localhost:5000" + data.image_url);
      } else if (data.image_base64) {
        setImageUrl("data:image/png;base64," + data.image_base64);
      } else {
        throw new Error("No image returned");
      }
    } catch (err) {
      setError(err.message || "Unexpected error occurred");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="container">
      <h1 className="title">GhostMachine Lab</h1>
      <p className="subtitle">AI Scene Generator</p>

      {/* Survey form inputs */}
      <form onSubmit={handleSubmit} className="form">
        {[
          { label: "Describe the environment:", name: "scene", placeholder: "e.g., desert bunker" },
          { label: "Mood or emotion:", name: "mood", placeholder: "e.g., tense, silent" },
          { label: "Time of day:", name: "timeOfDay", placeholder: "e.g., dawn, dusk" },
          { label: "Art style:", name: "style", placeholder: "e.g., infrared, blueprint" },
          { label: "Specific items:", name: "details", placeholder: "e.g., drone, broken console" },
        ].map(({ label, name, placeholder }) => (
          <label key={name} className="label">
            {label}
            <input
              type="text"
              name={name}
              value={answers[name]}
              onChange={handleChange}
              placeholder={placeholder}
              className="input"
              required
            />
          </label>
        ))}

        <button type="submit" className="button" disabled={loading}>
          {loading ? "Processing..." : "Generate Intelligence Image"}
        </button>
      </form>

      {error && <p className="error">Error: {error}</p>}

      {/* If image URL is received from backend, render image */}
      {imageUrl && (
        <div className="image-container">
          <img
            src={imageUrl}
            alt="AI generated scene"
            className="image"
            crossOrigin="anonymous"
            onError={() => console.log("Image failed to load", imageUrl)}
          />
        </div>
      )}
    </div>
  );
}
