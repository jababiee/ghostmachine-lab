import React, { useState } from "react";
import axios from "axios";
import "./App.css";

function App() {
  const [formData, setFormData] = useState({
    favoriteColor: "",
    favoriteAnimal: "",
    favoritePlace: "",
  });
  const [imageUrl, setImageUrl] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleChange = (e) => {
    setFormData((prev) => ({
      ...prev,
      [e.target.name]: e.target.value,
    }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);
    setImageUrl(null);

    try {
      const response = await axios.post("http://127.0.0.1:5000/generate-image", formData);
      setImageUrl(`data:image/png;base64,${response.data.image}`);
    } catch (error) {
      console.error("Error generating image:", error);
    }

    setLoading(false);
  };

  return (
    <div className="App">
      <h1>Survey Image Generator</h1>
      <form onSubmit={handleSubmit}>
        <label htmlFor="favoriteColor">Favorite Color</label>
        <input
          type="text"
          id="favoriteColor"
          name="favoriteColor"
          value={formData.favoriteColor}
          onChange={handleChange}
          required
          placeholder="e.g., Blue"
        />

        <label htmlFor="favoriteAnimal">Favorite Animal</label>
        <input
          type="text"
          id="favoriteAnimal"
          name="favoriteAnimal"
          value={formData.favoriteAnimal}
          onChange={handleChange}
          required
          placeholder="e.g., Cat"
        />

        <label htmlFor="favoritePlace">Favorite Place</label>
        <input
          type="text"
          id="favoritePlace"
          name="favoritePlace"
          value={formData.favoritePlace}
          onChange={handleChange}
          required
          placeholder="e.g., Beach"
        />

        <button type="submit" disabled={loading}>
          {loading ? "Generating..." : "Generate Image"}
        </button>
      </form>

      {imageUrl && <img src={imageUrl} alt="Generated" className="generated-image" />}
    </div>
  );
}

export default App;

