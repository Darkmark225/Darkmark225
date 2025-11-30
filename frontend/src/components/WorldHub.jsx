import { Award, Swords, ScrollText, ShoppingCart, Trophy, User, Users, Map } from 'lucide-react';

const WorldHub = ({ character, onNavigate, characters }) => {
  if (!character) {
    return (
      <div className="world-hub">
        <div className="hub-header">
          <h1 className="hub-title" data-testid="hub-title">Universe Warriors</h1>
          <p className="hub-subtitle">Open World Fighting Simulator</p>
        </div>

        <div className="no-character-state" data-testid="no-character-state">
          <div className="no-char-content">
            <User size={64} className="no-char-icon" />
            <h2>No Character Selected</h2>
            <p>Create a new warrior or select an existing one to begin your journey</p>
            
            <div className="char-actions">
              <button
                data-testid="create-char-btn"
                className="action-btn primary"
                onClick={() => onNavigate('creator')}
              >
                Create New Warrior
              </button>
              
              {characters.length > 0 && (
                <button
                  data-testid="select-char-btn"
                  className="action-btn secondary"
                  onClick={() => onNavigate('gallery')}
                >
                  Select Existing Warrior
                </button>
              )}
            </div>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="world-hub">
      {/* Header */}
      <div className="hub-header">
        <h1 className="hub-title" data-testid="hub-title">Universe Warriors</h1>
        <p className="hub-subtitle">Open World Fighting Simulator</p>
      </div>

      {/* Character Info Bar */}
      <div className="char-info-bar" data-testid="char-info-bar">
        <div className="char-avatar">
          {character.image_base64 && (
            <img
              src={`data:image/png;base64,${character.image_base64}`}
              alt={character.name}
            />
          )}
        </div>
        <div className="char-details">
          <h2 data-testid="char-name">{character.name}</h2>
          <p className="char-race">{character.race} • {character.character_class}</p>
        </div>
        <div className="char-stats-quick">
          <div className="stat-quick">
            <span className="stat-label">Level</span>
            <span className="stat-value" data-testid="char-level">{character.level}</span>
          </div>
          <div className="stat-quick">
            <span className="stat-label">Power</span>
            <span className="stat-value" data-testid="char-power">{character.power_level}</span>
          </div>
          <div className="stat-quick">
            <span className="stat-label">Gold</span>
            <span className="stat-value gold" data-testid="char-gold">{character.gold}</span>
          </div>
          <div className="stat-quick">
            <span className="stat-label">Rank</span>
            <span className="stat-value rank" data-testid="char-rank">{character.rank_points}</span>
          </div>
        </div>
        <button
          data-testid="change-char-btn"
          className="change-char-btn"
          onClick={() => onNavigate('gallery')}
        >
          <Users size={20} />
          Change Character
        </button>
      </div>

      {/* Hub Grid */}
      <div className="hub-grid">
        {/* Battle Arena */}
        <div
          className="hub-card battle-card"
          data-testid="battle-arena-card"
          onClick={() => onNavigate('battle')}
        >
          <div className="card-icon battle">
            <Swords size={48} />
          </div>
          <h3>Battle Arena</h3>
          <p>Challenge AI opponents or other players in epic battles</p>
          <div className="card-stats">
            <span>Wins: {character.wins}</span>
            <span>Losses: {character.losses}</span>
          </div>
        </div>

        {/* Mission Board */}
        <div
          className="hub-card mission-card"
          data-testid="mission-board-card"
          onClick={() => onNavigate('missions')}
        >
          <div className="card-icon mission">
            <ScrollText size={48} />
          </div>
          <h3>Mission Board</h3>
          <p>Take on story missions, side quests, and training challenges</p>
          <div className="card-badge">New Missions Available</div>
        </div>

        {/* Shop */}
        <div
          className="hub-card shop-card"
          data-testid="shop-card"
          onClick={() => onNavigate('shop')}
        >
          <div className="card-icon shop">
            <ShoppingCart size={48} />
          </div>
          <h3>Equipment Shop</h3>
          <p>Purchase powerful weapons, armor, and accessories</p>
          <div className="card-stats">
            <span>Gold: {character.gold}</span>
          </div>
        </div>

        {/* Tournament */}
        <div
          className="hub-card tournament-card"
          data-testid="tournament-card"
          onClick={() => onNavigate('tournament')}
        >
          <div className="card-icon tournament">
            <Trophy size={48} />
          </div>
          <h3>Tournament Hall</h3>
          <p>Compete in ranked battles and climb the leaderboard</p>
          <div className="card-stats">
            <span>Rank Points: {character.rank_points}</span>
          </div>
        </div>

        {/* Zone Explorer - Turn-Based Encounters */}
        <div
          className="hub-card explore-card"
          data-testid="explore-card"
          onClick={() => onNavigate('explore')}
        >
          <div className="card-icon explore">
            <Map size={48} />
          </div>
          <h3>Zone Explorer</h3>
          <p>Explore dangerous zones with turn-based encounters and battles</p>
          <div className="card-badge">Turn-Based Combat</div>
        </div>
      </div>
    </div>
  );
};

export default WorldHub;