import React, { useState } from "react";
import "./App.css";

function App() {
  const [color, setColor] = useState("");
  const [animal, setAnimal] = useState("");
  const [place, setPlace] = useState("");
  const [imageUrl, setImageUrl] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();

    const response = await fetch("http://localhost:5000/generate-image", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
      },
      body: JSON.stringify({ color, animal, place }),
    });

    const data = await response.json();
    setImageUrl(data.image_url);
  };

  return (
    <div className="App">
      <h1>Survey Image Generator</h1>
      <form onSubmit={handleSubmit}>
        <label>
          Favorite Color:
          <input
            type="text"
            value={color}
            onChange={(e) => setColor(e.target.value)}
            required
          />
        </label>
        <label>
          Favorite Animal:
          <input
            type="text"
            value={animal}
            onChange={(e) => setAnimal(e.target.value)}
            required
          />
        </label>
        <label>
          Favorite Place:
          <input
            type="text"
            value={place}
            onChange={(e) => setPlace(e.target.value)}
            required
          />
        </label>
        <button type="submit">Generate Image</button>
      </form>

      {imageUrl && (
        <div className="image-container">
          <h2>Generated Image:</h2>
          <img src={imageUrl} alt="Generated" />
        </div>
      )}
    </div>
  );
}

export default App;

