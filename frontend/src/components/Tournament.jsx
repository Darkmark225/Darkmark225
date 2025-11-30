import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, Trophy, Award, TrendingUp } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Tournament = ({ character, onTournamentComplete, onBack }) => {
  const [leaderboard, setLeaderboard] = useState([]);
  const [loading, setLoading] = useState(true);
  const [battling, setBattling] = useState(false);

  useEffect(() => {
    fetchLeaderboard();
  }, []);

  const fetchLeaderboard = async () => {
    try {
      const response = await axios.get(`${API}/leaderboard`);
      setLeaderboard(response.data);
    } catch (error) {
      console.error('Error fetching leaderboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const startRankedBattle = async () => {
    try {
      setBattling(true);
      toast.info('Finding ranked opponent...');

      await new Promise(resolve => setTimeout(resolve, 2000));

      const response = await axios.post(`${API}/battle`, {
        character_id: character.id,
        opponent_type: 'ai',
        battle_type: 'tournament'
      });

      if (response.data.result === 'win') {
        toast.success(`Victory! +10 Rank Points`);
      } else {
        toast.error('Defeat! -5 Rank Points');
      }

      if (onTournamentComplete) {
        onTournamentComplete();
      }

      fetchLeaderboard();
    } catch (error) {
      console.error('Tournament error:', error);
      toast.error('Tournament battle failed');
    } finally {
      setBattling(false);
    }
  };

  const getRankIcon = (index) => {
    switch (index) {
      case 0: return '🥇';
      case 1: return '🥈';
      case 2: return '🥉';
      default: return `#${index + 1}`;
    }
  };

  return (
    <div className="tournament">
      <div className="tournament-header">
        <button className="back-btn" onClick={onBack} data-testid="back-btn">
          <ArrowLeft size={20} />
          Back to Hub
        </button>
        <h1 className="tournament-title" data-testid="tournament-title">
          <Trophy size={32} />
          Tournament Hall
        </h1>
      </div>

      <div className="tournament-container">
        {/* Your Rank */}
        <div className="your-rank" data-testid="your-rank">
          <h2>Your Ranking</h2>
          <div className="rank-card">
            <div className="rank-stats">
              <div className="stat">
                <span className="stat-label">Rank Points</span>
                <span className="stat-value" data-testid="rank-points">{character.rank_points}</span>
              </div>
              <div className="stat">
                <span className="stat-label">Wins</span>
                <span className="stat-value win" data-testid="total-wins">{character.wins}</span>
              </div>
              <div className="stat">
                <span className="stat-label">Losses</span>
                <span className="stat-value loss" data-testid="total-losses">{character.losses}</span>
              </div>
              <div className="stat">
                <span className="stat-label">Win Rate</span>
                <span className="stat-value" data-testid="win-rate">
                  {character.wins + character.losses > 0
                    ? Math.round((character.wins / (character.wins + character.losses)) * 100)
                    : 0}%
                </span>
              </div>
            </div>
            
            <button
              className="ranked-battle-btn"
              onClick={startRankedBattle}
              disabled={battling}
              data-testid="ranked-battle-btn"
            >
              {battling ? (
                <>
                  <div className="spinner"></div>
                  Finding Opponent...
                </>
              ) : (
                <>
                  <Trophy size={24} />
                  Start Ranked Battle
                </>
              )}
            </button>
          </div>
        </div>

        {/* Leaderboard */}
        <div className="leaderboard-section">
          <h2>Top Warriors</h2>
          {loading ? (
            <div className="loading-state">
              <div className="spinner"></div>
              <p>Loading leaderboard...</p>
            </div>
          ) : (
            <div className="leaderboard-list">
              {leaderboard.map((player, index) => (
                <div
                  key={player.id}
                  className={`leaderboard-item ${player.id === character.id ? 'current-player' : ''}`}
                  data-testid={`leaderboard-item-${index}`}
                >
                  <div className="rank-position">
                    {getRankIcon(index)}
                  </div>
                  
                  <div className="player-avatar">
                    {player.image_base64 && (
                      <img
                        src={`data:image/png;base64,${player.image_base64}`}
                        alt={player.name}
                      />
                    )}
                  </div>

                  <div className="player-info">
                    <h4 data-testid={`player-name-${index}`}>{player.name}</h4>
                    <p>{player.race}</p>
                  </div>

                  <div className="player-stats">
                    <div className="stat-mini">
                      <Award size={16} />
                      <span data-testid={`player-rank-${index}`}>{player.rank_points}</span>
                    </div>
                    <div className="stat-mini">
                      <TrendingUp size={16} />
                      <span data-testid={`player-power-${index}`}>{player.power_level}</span>
                    </div>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      </div>
    </div>
  );
};

export default Tournament;