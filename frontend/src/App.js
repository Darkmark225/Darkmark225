import { useState, useEffect } from 'react';
import '@/App.css';
import axios from 'axios';
import WorldHub from '@/components/WorldHub';
import CharacterCreator from '@/components/CharacterCreator';
import CharacterGallery from '@/components/CharacterGallery';
import BattleArena from '@/components/BattleArena';
import MissionBoard from '@/components/MissionBoard';
import Shop from '@/components/Shop';
import Tournament from '@/components/Tournament';
import ZoneExplorer from '@/components/ZoneExplorer';
import { Toaster } from '@/components/ui/sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

function App() {
  const [characters, setCharacters] = useState([]);
  const [selectedCharacter, setSelectedCharacter] = useState(null);
  const [currentView, setCurrentView] = useState('hub');
  const [loading, setLoading] = useState(false);

  const fetchCharacters = async () => {
    try {
      setLoading(true);
      const response = await axios.get(`${API}/characters`);
      setCharacters(response.data);
      
      // Auto-select first character if none selected
      if (!selectedCharacter && response.data.length > 0) {
        setSelectedCharacter(response.data[0]);
      }
    } catch (error) {
      console.error('Error fetching characters:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchCharacters();
  }, []);

  const handleCharacterCreated = () => {
    fetchCharacters();
    setCurrentView('hub');
  };

  const handleCharacterDeleted = () => {
    fetchCharacters();
    setSelectedCharacter(null);
  };

  const handleCharacterSelect = (character) => {
    setSelectedCharacter(character);
    setCurrentView('hub');
  };

  const handleCharacterUpdate = async () => {
    if (selectedCharacter) {
      try {
        const response = await axios.get(`${API}/characters/${selectedCharacter.id}`);
        setSelectedCharacter(response.data);
        fetchCharacters();
      } catch (error) {
        console.error('Error updating character:', error);
      }
    }
  };

  const renderView = () => {
    switch (currentView) {
      case 'creator':
        return <CharacterCreator onCharacterCreated={handleCharacterCreated} />;
      case 'gallery':
        return (
          <CharacterGallery
            characters={characters}
            loading={loading}
            onCharacterDeleted={handleCharacterDeleted}
            onCharacterSelect={handleCharacterSelect}
          />
        );
      case 'battle':
        return (
          <BattleArena
            character={selectedCharacter}
            onBattleComplete={handleCharacterUpdate}
            onBack={() => setCurrentView('hub')}
          />
        );
      case 'missions':
        return (
          <MissionBoard
            character={selectedCharacter}
            onMissionComplete={handleCharacterUpdate}
            onBack={() => setCurrentView('hub')}
          />
        );
      case 'shop':
        return (
          <Shop
            character={selectedCharacter}
            onPurchase={handleCharacterUpdate}
            onBack={() => setCurrentView('hub')}
          />
        );
      case 'tournament':
        return (
          <Tournament
            character={selectedCharacter}
            onTournamentComplete={handleCharacterUpdate}
            onBack={() => setCurrentView('hub')}
          />
        );
      case 'explore':
        return (
          <ZoneExplorer
            character={selectedCharacter}
            onExploreComplete={handleCharacterUpdate}
            onBack={() => setCurrentView('hub')}
          />
        );
      default:
        return (
          <WorldHub
            character={selectedCharacter}
            onNavigate={setCurrentView}
            characters={characters}
          />
        );
    }
  };

  return (
    <div className="App">
      <Toaster position="top-right" />
      {renderView()}
    </div>
  );
}

export default App;