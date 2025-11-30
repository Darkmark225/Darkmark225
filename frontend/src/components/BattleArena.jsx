import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, Swords, Zap, Heart, Shield } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const BattleArena = ({ character, onBattleComplete, onBack }) => {
  const [battling, setBattling] = useState(false);
  const [battleResult, setBattleResult] = useState(null);
  const [battleAnimation, setBattleAnimation] = useState(false);

  const startBattle = async () => {
    try {
      setBattling(true);
      setBattleAnimation(true);
      setBattleResult(null);

      toast.info('Searching for opponent...');

      // Simulate battle animation delay (enemy generation takes time)
      await new Promise(resolve => setTimeout(resolve, 3000));

      const response = await axios.post(`${API}/battle`, {
        character_id: character.id,
        opponent_type: 'ai',
        battle_type: 'arena'
      });

      setBattleResult(response.data);
      setBattleAnimation(false);

      if (response.data.result === 'win') {
        toast.success(`Victory! Defeated ${response.data.opponent_name}! Earned ${response.data.gold_earned} gold and ${response.data.exp_earned} EXP`);
      } else {
        toast.error(`Defeated by ${response.data.opponent_name}! Earned ${response.data.gold_earned} gold and ${response.data.exp_earned} EXP`);
      }

      if (onBattleComplete) {
        onBattleComplete();
      }
    } catch (error) {
      console.error('Battle error:', error);
      toast.error('Battle failed');
      setBattleAnimation(false);
    } finally {
      setBattling(false);
    }
  };

  return (
    <div className="battle-arena">
      {/* Header */}
      <div className="arena-header">
        <button className="back-btn" onClick={onBack} data-testid="back-btn">
          <ArrowLeft size={20} />
          Back to Hub
        </button>
        <h1 className="arena-title" data-testid="arena-title">
          <Swords size={32} />
          Battle Arena
        </h1>
      </div>

      {/* Character Display */}
      <div className="battle-stage">
        <div className="fighter fighter-left">
          <div className="fighter-card">
            {character.image_base64 && (
              <img
                src={`data:image/png;base64,${character.image_base64}`}
                alt={character.name}
                className={battleAnimation ? 'battle-shake' : ''}
              />
            )}
            <div className="fighter-info">
              <h3 data-testid="fighter-name">{character.name}</h3>
              <div className="fighter-stats">
                <div className="stat">
                  <Heart size={16} />
                  <span>{character.hp}/{character.max_hp}</span>
                </div>
                <div className="stat">
                  <Zap size={16} />
                  <span>{character.ki}/{character.max_ki}</span>
                </div>
                <div className="stat">
                  <Shield size={16} />
                  <span>PWR: {character.power_level}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        <div className="vs-text">
          <span className="vs" data-testid="vs-text">VS</span>
        </div>

        <div className="fighter fighter-right">
          <div className="fighter-card opponent">
            {battleResult && battleResult.opponent_image_base64 ? (
              <img
                src={`data:image/png;base64,${battleResult.opponent_image_base64}`}
                alt={battleResult.opponent_name}
                className={battleAnimation ? 'battle-shake' : ''}
              />
            ) : (
              <div className="opponent-silhouette">
                <Swords size={64} />
              </div>
            )}
            <div className="fighter-info">
              <h3>{battleResult ? battleResult.opponent_name : '??? Opponent'}</h3>
              <p>{battleResult ? 'Enemy Warrior' : 'Searching...'}</p>
            </div>
          </div>
        </div>
      </div>

      {/* Battle Controls */}
      {!battleResult && (
        <div className="battle-controls">
          <button
            className="battle-btn"
            onClick={startBattle}
            disabled={battling}
            data-testid="start-battle-btn"
          >
            {battling ? (
              <>
                <div className="spinner"></div>
                Battle in Progress...
              </>
            ) : (
              <>
                <Swords size={24} />
                Start Battle
              </>
            )}
          </button>
        </div>
      )}

      {/* Battle Result */}
      {battleResult && (
        <div className="battle-result" data-testid="battle-result">
          <div className={`result-card ${battleResult.result}`}>
            <h2 className="result-title">
              {battleResult.result === 'win' ? '🏆 VICTORY!' : '💀 DEFEAT!'}
            </h2>
            
            <div className="result-details">
              <div className="result-row">
                <span>Opponent:</span>
                <span data-testid="opponent-name">{battleResult.opponent_name}</span>
              </div>
              <div className="result-row">
                <span>Damage Dealt:</span>
                <span className="damage-dealt" data-testid="damage-dealt">{battleResult.damage_dealt}</span>
              </div>
              <div className="result-row">
                <span>Damage Taken:</span>
                <span className="damage-taken" data-testid="damage-taken">{battleResult.damage_taken}</span>
              </div>
              <div className="result-divider"></div>
              <div className="result-row rewards">
                <span>Gold Earned:</span>
                <span className="gold" data-testid="gold-earned">+{battleResult.gold_earned}</span>
              </div>
              <div className="result-row rewards">
                <span>EXP Earned:</span>
                <span className="exp" data-testid="exp-earned">+{battleResult.exp_earned}</span>
              </div>
            </div>

            <button
              className="battle-btn"
              onClick={() => setBattleResult(null)}
              data-testid="battle-again-btn"
            >
              Battle Again
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default BattleArena;