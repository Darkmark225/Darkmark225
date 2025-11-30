import { useState } from 'react';
import axios from 'axios';
import { Slider } from '@/components/ui/slider';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const RACES = [
  'Ashborn', 'Ashborn-Gravecallers', 'Beastkin', 'Beastkin-Gravecallers', 'Beastkin-Hollowbloods',
  'Celestials', 'Celestials-Gravecallers', 'Celestials-Hollowbloods', 'Chronids', 'Contractborn',
  'Demi-Gods-Gravecallers', 'Demi-Gods-Hollowbloods', 'Dracari Hybrids', 'Draconians',
  'Draconians-Gravecallers', 'Draconians-Hollowbloods', 'Draconic Elf', 'Dragonkin', 'Dreamwalkers',
  'Dwarves', 'Dwarves-Gravecallers', 'Dwarves-Hollowbloods', 'Elves', 'Elves-Gravecallers',
  'Elves-Hollowbloods', 'Fairies', 'Gravecaller-Threadbound', 'Gravecallers', 'Gravecallers-Chronids',
  'Gravecallers-Dreamwalkers', 'Gravecallers-Mythkin', 'Gravecallers-Sigilborn', 'Gravecallers-Threadbound',
  'Hollowblood-Sigilborn', 'Hollowblood-Wraithkin', 'Hollowbloods', 'Hollowbloods-Ashborn',
  'Hollowbloods-Chronids', 'Hollowbloods-Dreamwalkers', 'Hollowbloods-Gravecallers', 'Hollowbloods-Mythkin',
  'Hollowbloods-Sigilborn', 'Hollowbloods-Threadbound', 'Humans', 'Humans-Gravecallers',
  'Humans-Hollowbloods', 'Mythkin', 'Pixes', 'Riftborn', 'Sigilborn', 'Succubi - Dreambound',
  'Threadbound', 'Umbrans', 'Umbrans-Gravecallers', 'Umbrans-Hollowbloods', 'Undead', 'Unknown',
  'Voidspawn', 'Wraithkin', 'Wraithkin-Gravecaller', 'Wraithkin-Gravecallers', 'Wraithkin-Hollowbloods',
  'Wightborn Harbinger', 'Ghoulkin Ravener', 'Lichborne Hollowmind', 'Vampire Bloodborn', 'Gravecaller',
  'Oblivionbound', 'Fiendling', 'Veilborn', 'Dreadshade', 'Seraphim', 'Lucidbound', 'Glimmerfae',
  'Hollow Seraph', 'Umbral Trickspawn', 'Echo Elf', 'Dracari', 'Spirit-Kin Revenant', 'Feydragon',
  'Ashborn Incarnate'
].sort();
const CLASSES = ['Warrior', 'Defender', 'Speedster', 'Mystic', 'Hybrid'];
const MAX_STAT_POINTS = 250;

const CharacterCreator = ({ onCharacterCreated }) => {
  const [name, setName] = useState('');
  const [race, setRace] = useState('Ashborn');
  const [characterClass, setCharacterClass] = useState('Warrior');
  const [stats, setStats] = useState({
    strength: 30,
    speed: 30,
    ki_power: 30,
    defense: 30,
    agility: 30
  });
  const [creating, setCreating] = useState(false);

  const totalPoints = Object.values(stats).reduce((sum, val) => sum + val, 0);
  const pointsRemaining = MAX_STAT_POINTS - totalPoints;

  const calculatePowerLevel = () => {
    return Math.floor(
      stats.strength * 2 +
      stats.speed * 2 +
      stats.ki_power * 3 +
      stats.defense * 1.5 +
      stats.agility * 1.5
    );
  };

  const handleStatChange = (statName, value) => {
    const newValue = value[0];
    const currentTotal = Object.values(stats).reduce((sum, val) => sum + val, 0);
    const difference = newValue - stats[statName];

    if (currentTotal + difference <= MAX_STAT_POINTS) {
      setStats(prev => ({
        ...prev,
        [statName]: newValue
      }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!name.trim()) {
      toast.error('Please enter a character name');
      return;
    }

    if (totalPoints > MAX_STAT_POINTS) {
      toast.error('You have exceeded the maximum stat points!');
      return;
    }

    try {
      setCreating(true);
      toast.info('Generating your warrior... This may take up to 1 minute');

      const response = await axios.post(`${API}/characters`, {
        name,
        race,
        character_class: characterClass,
        ...stats
      });

      toast.success(`${name} has been created with power level ${response.data.power_level}!`);
      
      // Reset form
      setName('');
      setRace('Ashborn');
      setCharacterClass('Warrior');
      setStats({
        strength: 30,
        speed: 30,
        ki_power: 30,
        defense: 30,
        agility: 30
      });

      if (onCharacterCreated) {
        onCharacterCreated();
      }
    } catch (error) {
      console.error('Error creating character:', error);
      toast.error(error.response?.data?.detail || 'Failed to create character');
    } finally {
      setCreating(false);
    }
  };

  return (
    <div className="character-creator">
      <h2 className="creator-title" data-testid="creator-title">Create Your Warrior</h2>
      
      <form onSubmit={handleSubmit}>
        <div className="creator-grid">
          {/* Left Column - Basic Info */}
          <div className="form-section">
            <h3>Basic Information</h3>
            
            <div className="form-group">
              <label htmlFor="name">Warrior Name</label>
              <input
                id="name"
                data-testid="character-name-input"
                type="text"
                className="form-input"
                value={name}
                onChange={(e) => setName(e.target.value)}
                placeholder="Enter warrior name"
                maxLength={30}
              />
            </div>

            <div className="form-group">
              <label htmlFor="race">Race</label>
              <select
                id="race"
                data-testid="character-race-select"
                className="form-input"
                value={race}
                onChange={(e) => setRace(e.target.value)}
              >
                {RACES.map(r => (
                  <option key={r} value={r}>{r}</option>
                ))}
              </select>
            </div>

            <div className="form-group">
              <label htmlFor="class">Class</label>
              <select
                id="class"
                data-testid="character-class-select"
                className="form-input"
                value={characterClass}
                onChange={(e) => setCharacterClass(e.target.value)}
              >
                {CLASSES.map(c => (
                  <option key={c} value={c}>{c}</option>
                ))}
              </select>
            </div>

            <div className="power-level-display">
              <p>Estimated Power Level</p>
              <div className="level" data-testid="power-level-display">{calculatePowerLevel()}</div>
            </div>
          </div>

          {/* Right Column - Stats */}
          <div className="form-section">
            <h3>Attributes</h3>
            
            <div className="points-remaining">
              <p>Points Remaining</p>
              <div className="points" data-testid="points-remaining">{pointsRemaining}</div>
            </div>

            {Object.entries(stats).map(([statName, value]) => (
              <div key={statName} className="stat-control">
                <div className="stat-header">
                  <span className="stat-label">
                    {statName.split('_').map(word => 
                      word.charAt(0).toUpperCase() + word.slice(1)
                    ).join(' ')}
                  </span>
                  <span className="stat-value" data-testid={`stat-${statName}-value`}>{value}</span>
                </div>
                <Slider
                  data-testid={`stat-${statName}-slider`}
                  value={[value]}
                  onValueChange={(val) => handleStatChange(statName, val)}
                  min={10}
                  max={100}
                  step={1}
                  className="stat-slider"
                />
              </div>
            ))}
          </div>
        </div>

        <button
          type="submit"
          data-testid="create-character-btn"
          className="create-button"
          disabled={creating || !name.trim() || pointsRemaining < 0}
        >
          {creating ? 'Creating Warrior...' : 'Create Warrior'}
        </button>
      </form>
    </div>
  );
};

export default CharacterCreator;