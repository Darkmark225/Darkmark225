import axios from 'axios';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const CharacterGallery = ({ characters, loading, onCharacterDeleted, onCharacterSelect }) => {
  const handleDelete = async (characterId, characterName) => {
    if (!window.confirm(`Are you sure you want to delete ${characterName}?`)) {
      return;
    }

    try {
      await axios.delete(`${API}/characters/${characterId}`);
      toast.success(`${characterName} has been deleted`);
      
      if (onCharacterDeleted) {
        onCharacterDeleted();
      }
    } catch (error) {
      console.error('Error deleting character:', error);
      toast.error('Failed to delete character');
    }
  };

  if (loading) {
    return (
      <div className="loading-state">
        <div className="loading-spinner"></div>
        <p>Loading warriors...</p>
      </div>
    );
  }

  if (characters.length === 0) {
    return (
      <div className="empty-state" data-testid="empty-gallery-state">
        <p>No warriors created yet</p>
        <p>Create your first warrior to begin your journey!</p>
      </div>
    );
  }

  return (
    <div className="character-gallery">
      <h2 className="gallery-title" data-testid="gallery-title">My Warriors</h2>
      
      <div className="gallery-grid">
        {characters.map((character) => (
          <div key={character.id} className="character-card" data-testid={`character-card-${character.id}`}>
            {character.image_base64 && (
              <img
                src={`data:image/png;base64,${character.image_base64}`}
                alt={character.name}
                className="character-image"
                data-testid={`character-image-${character.id}`}
              />
            )}
            
            <div className="character-info">
              <h3 className="character-name" data-testid={`character-name-${character.id}`}>{character.name}</h3>
              
              <div className="character-details">
                <span data-testid={`character-race-${character.id}`}>{character.race}</span>
                <span>•</span>
                <span data-testid={`character-class-${character.id}`}>{character.character_class}</span>
              </div>

              <div className="character-power">
                <p>Power Level</p>
                <div className="power-value" data-testid={`character-power-${character.id}`}>
                  {character.power_level}
                </div>
              </div>

              <div className="stats-grid">
                <div className="stat-item">
                  STR: <span data-testid={`character-strength-${character.id}`}>{character.strength}</span>
                </div>
                <div className="stat-item">
                  SPD: <span data-testid={`character-speed-${character.id}`}>{character.speed}</span>
                </div>
                <div className="stat-item">
                  KI: <span data-testid={`character-ki-${character.id}`}>{character.ki_power}</span>
                </div>
                <div className="stat-item">
                  DEF: <span data-testid={`character-defense-${character.id}`}>{character.defense}</span>
                </div>
                <div className="stat-item">
                  AGI: <span data-testid={`character-agility-${character.id}`}>{character.agility}</span>
                </div>
              </div>

              <div className="character-actions">
                {onCharacterSelect && (
                  <button
                    data-testid={`select-character-btn-${character.id}`}
                    className="select-button"
                    onClick={() => onCharacterSelect(character)}
                  >
                    Select Warrior
                  </button>
                )}
                <button
                  data-testid={`delete-character-btn-${character.id}`}
                  className="delete-button"
                  onClick={() => handleDelete(character.id, character.name)}
                >
                  Delete
                </button>
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default CharacterGallery;