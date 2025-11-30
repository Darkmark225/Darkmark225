import { useState, useEffect } from 'react';
import axios from 'axios';
import { ArrowLeft, ShoppingCart, Sword, Shield, Gem, Coins } from 'lucide-react';
import { toast } from 'sonner';

const BACKEND_URL = process.env.REACT_APP_BACKEND_URL;
const API = `${BACKEND_URL}/api`;

const Shop = ({ character, onPurchase, onBack }) => {
  const [equipment, setEquipment] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchEquipment();
  }, []);

  const fetchEquipment = async () => {
    try {
      const response = await axios.get(`${API}/shop/equipment`);
      setEquipment(response.data);
    } catch (error) {
      console.error('Error fetching equipment:', error);
    } finally {
      setLoading(false);
    }
  };

  const buyEquipment = async (item) => {
    if (character.gold < item.price) {
      toast.error('Not enough gold!');
      return;
    }

    try {
      await axios.post(`${API}/shop/buy/${character.id}/${item.id}`);
      toast.success(`Purchased ${item.name}!`);
      
      if (onPurchase) {
        onPurchase();
      }
    } catch (error) {
      console.error('Purchase error:', error);
      toast.error(error.response?.data?.detail || 'Purchase failed');
    }
  };

  const getEquipmentIcon = (type) => {
    switch (type) {
      case 'weapon':
        return <Sword size={32} />;
      case 'armor':
        return <Shield size={32} />;
      case 'accessory':
        return <Gem size={32} />;
      default:
        return <ShoppingCart size={32} />;
    }
  };

  return (
    <div className="shop">
      <div className="shop-header">
        <button className="back-btn" onClick={onBack} data-testid="back-btn">
          <ArrowLeft size={20} />
          Back to Hub
        </button>
        <h1 className="shop-title" data-testid="shop-title">
          <ShoppingCart size={32} />
          Equipment Shop
        </h1>
        <div className="gold-display" data-testid="gold-display">
          <Coins size={24} />
          <span>{character.gold} Gold</span>
        </div>
      </div>

      <div className="shop-container">
        {loading ? (
          <div className="loading-state">
            <div className="spinner"></div>
            <p>Loading shop...</p>
          </div>
        ) : (
          <div className="shop-grid">
            {equipment.map((item) => (
              <div
                key={item.id}
                className="shop-item"
                data-testid={`shop-item-${item.id}`}
              >
                <div className={`item-icon ${item.equipment_type}`}>
                  {getEquipmentIcon(item.equipment_type)}
                </div>

                <h3 className="item-name" data-testid={`item-name-${item.id}`}>
                  {item.name}
                </h3>

                <div className="item-type">{item.equipment_type}</div>

                <p className="item-desc">{item.description}</p>

                <div className="item-stats">
                  {item.power_boost > 0 && (
                    <div className="stat-boost power">
                      <Sword size={16} />
                      <span>+{item.power_boost} Power</span>
                    </div>
                  )}
                  {item.defense_boost > 0 && (
                    <div className="stat-boost defense">
                      <Shield size={16} />
                      <span>+{item.defense_boost} Defense</span>
                    </div>
                  )}
                </div>

                <div className="item-price">
                  <Coins size={20} />
                  <span data-testid={`item-price-${item.id}`}>{item.price} Gold</span>
                </div>

                <button
                  className="buy-btn"
                  onClick={() => buyEquipment(item)}
                  disabled={character.gold < item.price}
                  data-testid={`buy-btn-${item.id}`}
                >
                  {character.gold < item.price ? 'Not Enough Gold' : 'Purchase'}
                </button>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
};

export default Shop;