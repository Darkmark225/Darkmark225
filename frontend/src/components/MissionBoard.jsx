import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, Target, Award, Coins } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const MissionBoard = ({ character, onMissionComplete, onBack }) => {
  const [missions, setMissions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [selectedMission, setSelectedMission] = useState(null);
  const [battling, setBattling] = useState(false);

  useEffect(() => {
    fetchMissions();
  }, []);

  const fetchMissions = async () => {
    try {
      const response = await axios.get(`${API}/missions`);
      setMissions(response.data);
    } catch (error) {
      console.error('Error fetching missions:', error);
    } finally {
      setLoading(false);
    }
  };

  const startMission = async (mission) => {
    try {
      setBattling(true);
      setSelectedMission(mission);
      toast.info(`Mission starting: ${mission.name}`);

      await new Promise(resolve => setTimeout(resolve, 2000));

      const response = await axios.post(`${API}/battle`, {
        character_id: character.id,
        opponent_type: 'ai',
        mission_id: mission.id,
        battle_type: 'mission'
      });

      if (response.data.result === 'win') {
        toast.success(`Mission Complete! Defeated ${response.data.opponent_name}! Earned ${response.data.gold_earned} gold and ${response.data.exp_earned} EXP`);
      } else {
        toast.error(`Mission Failed! Defeated by ${response.data.opponent_name}. Try again with better equipment.`);
      }

      if (onMissionComplete) {
        onMissionComplete();
      }

      setSelectedMission(null);
    } catch (error) {
      console.error('Mission error:', error);
      toast.error('Mission failed');
    } finally {
      setBattling(false);
    }
  };

  const getDifficultyClass = (difficulty) => {
    switch (difficulty) {
      case 'easy': return 'difficulty-easy';
      case 'medium': return 'difficulty-medium';
      case 'hard': return 'difficulty-hard';
      case 'extreme': return 'difficulty-extreme';
      default: return '';
    }
  };

  const getMissionTypeIcon = (type) => {
    switch (type) {
      case 'story': return '📖';
      case 'side': return '⭐';
      case 'training': return '🎯';
      default: return '📋';
    }
  };

  return (
    <div className="mission-board">
      <div className="mission-header">
        <button className="back-btn" onClick={onBack} data-testid="back-btn">
          <ArrowLeft size={20} />
          Back to Hub
        </button>
        <h1 className="mission-title" data-testid="mission-title">
          <Target size={32} />
          Mission Board
        </h1>
      </div>

      <div className="missions-container">
        {loading ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading missions...</p>
          </div>
        ) : (
          <div className="missions-grid">
            {missions.map((mission) => (
              <div
                key={mission.id}
                className="mission-card"
                data-testid={`mission-card-${mission.id}`}
              >
                {/* Enemy Visual */}
                <div className="mission-enemy-visual">
                  {mission.enemy_image_base64 ? (
                    <img
                      src={`data:image/png;base64,${mission.enemy_image_base64}`}
                      alt={mission.enemy_name}
                      className="enemy-image"
                    />
                  ) : (
                    <div className="enemy-placeholder">
                      <Target size={48} />
                    </div>
                  )}
                </div>

                <div className="mission-type">
                  {getMissionTypeIcon(mission.mission_type)}
                  <span>{mission.mission_type}</span>
                </div>
                
                <h3 className="mission-name" data-testid={`mission-name-${mission.id}`}>
                  {mission.name}
                </h3>
                
                <p className="mission-desc">{mission.description}</p>

                <div className={`mission-difficulty ${getDifficultyClass(mission.difficulty)}`}>
                  Difficulty: {mission.difficulty.toUpperCase()}
                </div>

                <div className="mission-enemy">
                  <strong>Enemy:</strong> {mission.enemy_name}
                </div>

                <div className="mission-enemy">
                  Power: {mission.enemy_power_level}
                </div>

                <div className="mission-rewards">
                  <div className="reward">
                    <Coins size={16} />
                    <span>{mission.reward_gold} Gold</span>
                  </div>
                  <div className="reward">
                    <Award size={16} />
                    <span>{mission.reward_exp} EXP</span>
                  </div>
                </div>

                <button
                  className="mission-btn"
                  onClick={() => startMission(mission)}
                  disabled={battling || character.power_level < mission.enemy_power_level * 0.5}
                  data-testid={`start-mission-btn-${mission.id}`}
                >
                  {character.power_level < mission.enemy_power_level * 0.5
                    ? 'Too Difficult'
                    : battling && selectedMission?.id === mission.id
                    ? 'In Progress...'
                    : 'Start Mission'}
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default MissionBoard;