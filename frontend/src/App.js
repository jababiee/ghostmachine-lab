import React, { useState } from "react";

function App() {
  const [formData, setFormData] = useState({
    color: "",
    animal: "",
    place: ""
  });

  const [imageUrl, setImageUrl] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleChange = (e) => {
    setFormData({...formData, [e.target.name]: e.target.value});
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setImageUrl(null);

    try {
      const response = await fetch("http://localhost:5000/generate-image", {
        method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify(formData),
      });

      if (!response.ok) throw new Error("Failed to generate image");

      const data = await response.json();
      setImageUrl("http://localhost:5000" + data.image_url);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{
      backgroundColor: "#121212",
      color: "#eee",
      minHeight: "100vh",
      padding: "30px",
      fontFamily: "'Segoe UI', Tahoma, Geneva, Verdana, sans-serif"
    }}>
      <h1 style={{color: "#bb86fc", marginBottom: "20px"}}>Survey Image Generator</h1>

      <form onSubmit={handleSubmit} style={{
        display: "flex",
        flexDirection: "column",
        maxWidth: "400px",
        gap: "15px"
      }}>
        <input
          type="text"
          name="color"
          placeholder="Color"
          value={formData.color}
          onChange={handleChange}
          required
          style={{
            padding: "10px",
            borderRadius: "5px",
            border: "1px solid #333",
            backgroundColor: "#1f1f1f",
            color: "#eee",
          }}
        />
        <input
          type="text"
          name="animal"
          placeholder="Animal"
          value={formData.animal}
          onChange={handleChange}
          required
          style={{
            padding: "10px",
            borderRadius: "5px",
            border: "1px solid #333",
            backgroundColor: "#1f1f1f",
            color: "#eee",
          }}
        />
        <input
          type="text"
          name="place"
          placeholder="Place"
          value={formData.place}
          onChange={handleChange}
          required
          style={{
            padding: "10px",
            borderRadius: "5px",
            border: "1px solid #333",
            backgroundColor: "#1f1f1f",
            color: "#eee",
          }}
        />
        <button
          type="submit"
          disabled={loading}
          style={{
            padding: "12px",
            borderRadius: "5px",
            border: "none",
            backgroundColor: "#bb86fc",
            color: "#121212",
            fontWeight: "bold",
            cursor: loading ? "not-allowed" : "pointer"
          }}
        >
          {loading ? "Generating..." : "Generate Image"}
        </button>
      </form>

      {error && <p style={{color: "#cf6679", marginTop: "20px"}}>{error}</p>}

      {imageUrl && (
        <div style={{marginTop: "30px"}}>
          <h2>Generated Image:</h2>
          <img
            src={imageUrl}
            alt="Survey result"
            style={{
              maxWidth: "100%",
              borderRadius: "8px",
              border: "2px solid #bb86fc",
              marginTop: "10px"
            }}
          />
        </div>
      )}
    </div>
  );
}

export default App;

