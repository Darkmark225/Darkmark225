import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, Map, Swords, TrendingUp } from 'lucide-react';
import { toast } from 'sonner';
import TurnBasedBattle from './TurnBasedBattle';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const ZoneExplorer = ({ character, onExploreComplete, onBack }) => {
  const [zones, setZones] = useState([]);
  const [loading, setLoading] = useState(true);
  const [activeBattle, setActiveBattle] = useState(null);
  const [exploring, setExploring] = useState(false);

  useEffect(() => {
    fetchZones();
  }, []);

  const fetchZones = async () => {
    try {
      const response = await axios.get(`${API}/zones`);
      setZones(response.data);
    } catch (error) {
      console.error('Error fetching zones:', error);
    } finally {
      setLoading(false);
    }
  };

  const exploreZone = async (zone) => {
    if (character.level < zone.min_level) {
      toast.error(`You need to be level ${zone.min_level} to explore this zone!`);
      return;
    }

    try {
      setExploring(true);
      toast.info(`Exploring ${zone.name}...`);

      // Encounter check
      if (Math.random() < zone.encounter_rate) {
        // Start encounter
        const response = await axios.post(`${API}/encounter/start`, {
          character_id: character.id,
          zone_name: zone.name
        });

        setActiveBattle(response.data.id);
        toast.success('Enemy encounter!');
      } else {
        toast.info('No enemies found. Safe passage.');
        setExploring(false);
      }
    } catch (error) {
      console.error('Exploration error:', error);
      toast.error('Failed to explore zone');
      setExploring(false);
    }
  };

  const handleBattleComplete = async () => {
    setActiveBattle(null);
    setExploring(false);
    
    if (onExploreComplete) {
      onExploreComplete();
    }
  };

  if (activeBattle) {
    return (
      <TurnBasedBattle
        character={character}
        battleId={activeBattle}
        onBattleComplete={handleBattleComplete}
        onBack={() => {
          setActiveBattle(null);
          setExploring(false);
        }}
      />
    );
  }

  const getZoneDangerLevel = (encounterRate) => {
    if (encounterRate >= 0.8) return { label: 'EXTREME', class: 'danger-extreme' };
    if (encounterRate >= 0.6) return { label: 'HIGH', class: 'danger-high' };
    if (encounterRate >= 0.4) return { label: 'MEDIUM', class: 'danger-medium' };
    return { label: 'LOW', class: 'danger-low' };
  };

  return (
    <div className=\"zone-explorer\">
      {/* Header */}
      <div className=\"explorer-header\">
        <button className=\"back-btn\" onClick={onBack} data-testid=\"back-btn\">
          <ArrowLeft size={20} />
          Back to Hub
        </button>
        <h1 className=\"explorer-title\" data-testid=\"explorer-title\">
          <Map size={32} />
          Zone Explorer
        </h1>
      </div>

      <div className=\"explorer-intro\">
        <p>Explore dangerous zones to encounter wild enemies and gain experience!</p>
        <p className=\"tip\">Higher encounter rates mean more frequent battles.</p>
      </div>

      {/* Zones Grid */}
      <div className=\"zones-container\">
        {loading ? (
          <div className=\"loading-state\">
            <div className=\"spinner\"></div>
            <p>Loading zones...</p>
          </div>
        ) : (
          <div className=\"zones-grid\">
            {zones.map((zone, index) => {
              const danger = getZoneDangerLevel(zone.encounter_rate);
              const isLocked = character.level < zone.min_level;

              return (
                <div
                  key={index}
                  className={`zone-card ${isLocked ? 'locked' : ''}`}
                  data-testid={`zone-card-${index}`}
                >
                  <div className=\"zone-header\">
                    <h3 className=\"zone-name\" data-testid={`zone-name-${index}`}>
                      {zone.name}
                    </h3>
                    {isLocked && (
                      <div className=\"lock-badge\">🔒 Lvl {zone.min_level}</div>
                    )}
                  </div>

                  <div className=\"zone-info\">
                    <div className=\"zone-stat\">
                      <span className=\"stat-label\">Min Level:</span>
                      <span className=\"stat-value\">{zone.min_level}</span>
                    </div>
                    <div className=\"zone-stat\">
                      <span className=\"stat-label\">Encounter Rate:</span>
                      <span className=\"stat-value\">{Math.round(zone.encounter_rate * 100)}%</span>
                    </div>
                    <div className={`danger-badge ${danger.class}`}>
                      Danger: {danger.label}
                    </div>
                  </div>

                  <button
                    className=\"explore-btn\"
                    onClick={() => exploreZone(zone)}
                    disabled={isLocked || exploring}
                    data-testid={`explore-btn-${index}`}
                  >
                    {exploring ? (
                      <>
                        <div className=\"spinner-small\"></div>
                        Exploring...
                      </>
                    ) : isLocked ? (
                      '🔒 Locked'
                    ) : (
                      <>
                        <Swords size={20} />
                        Explore Zone
                      </>
                    )}
                  </button>
                </div>
              );
            })}
          </div>
        )}
      </div>
    </div>
  );
};

export default ZoneExplorer;
