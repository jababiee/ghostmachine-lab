import React, { useState } from 'react';
import './App.css';

function App() {
  const [color, setColor] = useState('');
  const [animal, setAnimal] = useState('');
  const [place, setPlace] = useState('');
  const [imageUrl, setImageUrl] = useState(null);
  const [loading, setLoading] = useState(false);

  const handleSubmit = async (e) => {
    e.preventDefault();
    setLoading(true);

    try {
      const response = await fetch('http://localhost:5000/generate-image', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ color, animal, place }),
      });

      const data = await response.json();
      setImageUrl(data.image_url); // Assuming your Flask backend returns { "image_url": ... }
    } catch (error) {
      console.error('Error generating image:', error);
    }

    setLoading(false);
  };

  return (
    <div className="App">
      <h1>Survey Image Generator</h1>
      <form onSubmit={handleSubmit}>
        <input
          type="text"
          placeholder="Favorite color"
          value={color}
          onChange={(e) => setColor(e.target.value)}
          required
        />
        <input
          type="text"
          placeholder="Favorite animal"
          value={animal}
          onChange={(e) => setAnimal(e.target.value)}
          required
        />
        <input
          type="text"
          placeholder="Favorite place"
          value={place}
          onChange={(e) => setPlace(e.target.value)}
          required
        />
        <button type="submit" disabled={loading}>
          {loading ? 'Generating...' : 'Submit'}
        </button>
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

