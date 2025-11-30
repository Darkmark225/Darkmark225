import { useState, useEffect } from "react";
import "@/App.css";
import axios from "axios";
import CharacterCreator from "@/components/CharacterCreator";
import CharacterGallery from "@/components/CharacterGallery";
import { Toaster } from "@/components/ui/sonner";

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [characters, setCharacters] = useState([]);
  const [loading, setLoading] = useState(false);
  const [activeView, setActiveView] = useState('creator');

  const fetchCharacters = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/characters`);
      setCharacters(response.data);
    } catch (error) {
      console.error("Error fetching characters:", error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCharacters();
  }, []);

  const handleCharacterCreated = () => {
    fetchCharacters();
    setActiveView('gallery');
  };

  const handleCharacterDeleted = () => {
    fetchCharacters();
  };

  return (
    <div className="App">
      <Toaster position="top-right" />
      
      {/* Hero Header */}
      <header className="hero-header">
        <div className="hero-content">
          <h1 className="hero-title" data-testid="app-title">Universe Warriors</h1>
          <p className="hero-subtitle">Create Your Ultimate Fighter</p>
        </div>
      </header>

      {/* Navigation */}
      <nav className="navigation">
        <button
          data-testid="creator-tab-btn"
          className={`nav-btn ${activeView === 'creator' ? 'active' : ''}`}
          onClick={() => setActiveView('creator')}
        >
          Create Warrior
        </button>
        <button
          data-testid="gallery-tab-btn"
          className={`nav-btn ${activeView === 'gallery' ? 'active' : ''}`}
          onClick={() => setActiveView('gallery')}
        >
          My Warriors ({characters.length})
        </button>
      </nav>

      {/* Main Content */}
      <main className="main-content">
        {activeView === 'creator' ? (
          <CharacterCreator onCharacterCreated={handleCharacterCreated} />
        ) : (
          <CharacterGallery
            characters={characters}
            loading={loading}
            onCharacterDeleted={handleCharacterDeleted}
          />
        )}
      </main>
    </div>
  );
}

export default App;