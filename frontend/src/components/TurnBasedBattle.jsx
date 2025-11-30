import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, Swords, Heart, Zap, Shield, Target } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const TurnBasedBattle = ({ character, battleId, onBattleComplete, onBack }) => {
  const [battleState, setBattleState] = useState(null);
  const [loading, setLoading] = useState(true);
  const [selectedTarget, setSelectedTarget] = useState(null);
  const [selectedAction, setSelectedAction] = useState(null);
  const [processing, setProcessing] = useState(false);

  useEffect(() => {
    if (battleId) {
      fetchBattleState();
    }
  }, [battleId]);

  const fetchBattleState = async () => {
    try {
      const response = await axios.get(`${API}/encounter/${battleId}`);
      setBattleState(response.data);
      
      // Auto-select first alive enemy
      const firstAliveEnemy = response.data.enemies.find(e => e.hp > 0);
      if (firstAliveEnemy) {
        setSelectedTarget(firstAliveEnemy.id);
      }
    } catch (error) {
      console.error('Error fetching battle state:', error);
      toast.error('Failed to load battle');
    } finally {
      setLoading(false);
    }
  };

  const executeTurn = async (actionType) => {
    if (processing || !selectedTarget) return;
    
    try {
      setProcessing(true);
      
      const response = await axios.post(`${API}/encounter/turn`, {
        battle_id: battleId,
        action: {
          action_type: actionType,
          target_id: selectedTarget
        }
      });

      setBattleState(response.data);
      
      // Show latest log messages
      const recentLogs = response.data.combat_log.slice(-3);
      recentLogs.forEach(log => {
        if (log.damage > 0) {
          toast.info(log.message);
        }
      });

      // Check battle end
      if (response.data.battle_status === 'won') {
        toast.success('Victory! Battle complete!');
        setTimeout(() => {
          if (onBattleComplete) {
            onBattleComplete();
          }
        }, 2000);
      } else if (response.data.battle_status === 'lost') {
        toast.error('Defeat! You have been defeated.');
        setTimeout(() => {
          if (onBattleComplete) {
            onBattleComplete();
          }
        }, 2000);
      }
    } catch (error) {
      console.error('Turn execution error:', error);
      toast.error('Failed to execute turn');
    } finally {
      setProcessing(false);
      setSelectedAction(null);
    }
  };

  if (loading) {
    return (
      <div className=\"turn-battle-container\">
        <div className=\"loading-state\">
          <div className=\"spinner\"></div>
          <p>Loading battle...</p>
        </div>
      </div>
    );
  }

  if (!battleState) {
    return (
      <div className=\"turn-battle-container\">
        <div className=\"error-state\">
          <p>Battle not found</p>
          <button onClick={onBack} className=\"back-btn\">Back to Hub</button>
        </div>
      </div>
    );
  }

  const currentCharacter = {
    ...character,
    hp: battleState.character_hp,
    ki: battleState.character_ki
  };

  const isPlayerTurn = battleState.turn_order[battleState.current_turn % battleState.turn_order.length] === character.id;
  const aliveEnemies = battleState.enemies.filter(e => e.hp > 0);

  return (
    <div className=\"turn-battle-container\" data-testid=\"turn-battle-container\">
      {/* Header */}
      <div className=\"battle-header\">
        <button className=\"back-btn\" onClick={onBack} data-testid=\"back-to-hub-btn\">
          <ArrowLeft size={20} />
          {battleState.battle_status !== 'active' ? 'Back to Hub' : 'Flee Battle'}
        </button>
        <h1 className=\"battle-title\" data-testid=\"battle-title\">
          <Swords size={32} />
          {battleState.zone_name || 'Turn-Based Battle'}
        </h1>
        <div className=\"turn-counter\" data-testid=\"turn-counter\">
          Turn {battleState.current_turn + 1}
        </div>
      </div>

      {/* Battle Field */}
      <div className=\"turn-battle-field\">
        {/* Player Side */}
        <div className=\"combatant-section player-section\">
          <h3 className=\"section-title\">Your Warrior</h3>
          <div className={`combatant-card ${isPlayerTurn ? 'active-turn' : ''}`}>
            {character.image_base64 && (
              <img
                src={`data:image/png;base64,${character.image_base64}`}
                alt={character.name}
                className=\"combatant-image\"
              />
            )}
            <div className=\"combatant-info\">
              <h4 data-testid=\"player-name\">{character.name}</h4>
              <div className=\"stat-bars\">
                <div className=\"stat-bar\">
                  <div className=\"stat-label\">
                    <Heart size={14} />
                    <span>HP</span>
                  </div>
                  <div className=\"bar-container\">
                    <div
                      className=\"bar hp-bar\"
                      style={{ width: `${(currentCharacter.hp / character.max_hp) * 100}%` }}
                      data-testid=\"player-hp-bar\"
                    ></div>
                  </div>
                  <span className=\"stat-value\" data-testid=\"player-hp\">{currentCharacter.hp}/{character.max_hp}</span>
                </div>
                <div className=\"stat-bar\">
                  <div className=\"stat-label\">
                    <Zap size={14} />
                    <span>Ki</span>
                  </div>
                  <div className=\"bar-container\">
                    <div
                      className=\"bar ki-bar\"
                      style={{ width: `${(currentCharacter.ki / character.max_ki) * 100}%` }}
                      data-testid=\"player-ki-bar\"
                    ></div>
                  </div>
                  <span className=\"stat-value\" data-testid=\"player-ki\">{currentCharacter.ki}/{character.max_ki}</span>
                </div>
              </div>
            </div>
          </div>
        </div>

        {/* Enemy Side */}
        <div className=\"combatant-section enemy-section\">
          <h3 className=\"section-title\">Enemies</h3>
          <div className=\"enemies-grid\">
            {battleState.enemies.map((enemy) => (
              <div
                key={enemy.id}
                className={`combatant-card enemy-card ${
                  selectedTarget === enemy.id ? 'selected' : ''
                } ${enemy.hp <= 0 ? 'defeated' : ''}`}
                onClick={() => enemy.hp > 0 && setSelectedTarget(enemy.id)}
                data-testid={`enemy-card-${enemy.id}`}
              >
                {enemy.image_base64 ? (
                  <img
                    src={`data:image/png;base64,${enemy.image_base64}`}
                    alt={enemy.name}
                    className=\"combatant-image\"
                  />
                ) : (
                  <div className=\"enemy-placeholder\">
                    <Target size={48} />
                  </div>
                )}
                <div className=\"combatant-info\">
                  <h4 data-testid={`enemy-name-${enemy.id}`}>{enemy.name}</h4>
                  <div className=\"stat-bars\">
                    <div className=\"stat-bar\">
                      <div className=\"stat-label\">
                        <Heart size={14} />
                        <span>HP</span>
                      </div>
                      <div className=\"bar-container\">
                        <div
                          className=\"bar hp-bar\"
                          style={{ width: `${(enemy.hp / enemy.max_hp) * 100}%` }}
                          data-testid={`enemy-hp-bar-${enemy.id}`}
                        ></div>
                      </div>
                      <span className=\"stat-value\" data-testid={`enemy-hp-${enemy.id}`}>
                        {enemy.hp}/{enemy.max_hp}
                      </span>
                    </div>
                  </div>
                </div>
                {enemy.hp <= 0 && (
                  <div className=\"defeated-overlay\">DEFEATED</div>
                )}
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Combat Log */}
      <div className=\"combat-log-section\">
        <h3 className=\"log-title\">Combat Log</h3>
        <div className=\"combat-log\" data-testid=\"combat-log\">
          {battleState.combat_log.slice(-5).reverse().map((log, index) => (
            <div key={index} className=\"log-entry\" data-testid={`log-entry-${index}`}>
              <span className=\"log-turn\">T{log.turn + 1}:</span>
              <span className=\"log-message\">{log.message}</span>
            </div>
          ))}
        </div>
      </div>

      {/* Action Bar */}
      {battleState.battle_status === 'active' && (
        <div className=\"action-bar\">
          {isPlayerTurn ? (
            <>
              <div className=\"turn-indicator active\" data-testid=\"turn-indicator\">
                <Swords size={20} />
                Your Turn!
              </div>
              <div className=\"action-buttons\">
                <button
                  className=\"action-btn attack-btn\"
                  onClick={() => executeTurn('attack')}
                  disabled={processing || aliveEnemies.length === 0}
                  data-testid=\"attack-btn\"
                >
                  <Swords size={20} />
                  Attack
                </button>
                <button
                  className=\"action-btn special-btn\"
                  onClick={() => executeTurn('special')}
                  disabled={processing || currentCharacter.ki < 20 || aliveEnemies.length === 0}
                  data-testid=\"special-btn\"
                >
                  <Zap size={20} />
                  Special (20 Ki)
                </button>
                <button
                  className=\"action-btn defend-btn\"
                  onClick={() => executeTurn('defend')}
                  disabled={processing}
                  data-testid=\"defend-btn\"
                >
                  <Shield size={20} />
                  Defend (+10 Ki)
                </button>
              </div>
            </>
          ) : (
            <div className=\"turn-indicator enemy-turn\" data-testid=\"enemy-turn-indicator\">
              <Target size={20} />
              Enemy Turn - Processing...
            </div>
          )}
        </div>
      )}

      {/* Battle Result */}
      {battleState.battle_status !== 'active' && (
        <div className=\"battle-result-overlay\">
          <div className={`result-card ${battleState.battle_status}`}>
            <h2 data-testid=\"battle-result\">
              {battleState.battle_status === 'won' ? '🏆 VICTORY!' : '💀 DEFEAT!'}
            </h2>
            <p>Battle lasted {battleState.current_turn} turns</p>
            <button
              className=\"continue-btn\"
              onClick={onBattleComplete}
              data-testid=\"continue-btn\"
            >
              Continue
            </button>
          </div>
        </div>
      )}
    </div>
  );
};

export default TurnBasedBattle;
