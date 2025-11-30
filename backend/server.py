from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional
import uuid
from datetime import datetime, timezone
import base64
import random
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

# MongoDB connection
mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

# Create the main app without a prefix
app = FastAPI()

# Create a router with the /api prefix
api_router = APIRouter(prefix="/api")

# Initialize OpenAI Image Generation
api_key = os.environ.get('EMERGENT_LLM_KEY', '')
image_gen = OpenAIImageGeneration(api_key=api_key)

# Enemy templates for visual generation
ENEMY_TYPES = [
    {"name": "Shadow Warrior", "description": "dark shadowy warrior, menacing pose, purple and black energy aura"},
    {"name": "Forest Guardian", "description": "nature elemental warrior, green armor, forest guardian with wooden armor"},
    {"name": "Fire Demon", "description": "demonic warrior with fire powers, red and orange flames, burning aura"},
    {"name": "Ice Knight", "description": "frozen warrior in ice armor, blue and white frost aura, crystalline armor"},
    {"name": "Thunder Beast", "description": "beast warrior with lightning powers, electric yellow aura, crackling energy"},
    {"name": "Void Assassin", "description": "dark assassin from the void, black and purple, mysterious shadowy figure"},
    {"name": "Crystal Golem", "description": "massive crystal warrior, gemstone body, glowing with magical energy"},
    {"name": "Plasma Soldier", "description": "futuristic soldier with plasma weapons, neon cyan and magenta energy"},
    {"name": "Ancient Dragon", "description": "powerful dragon warrior hybrid, scales and wings, golden aura"},
    {"name": "Chaos Champion", "description": "chaotic warrior with multi-colored energy, swirling reality-bending powers"},
]

# Define Models
class Skill(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    damage: int
    ki_cost: int
    skill_type: str
    description: str

class Equipment(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    equipment_type: str
    power_boost: int
    defense_boost: int
    price: int
    description: str

class EnemyCharacter(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    enemy_type: str
    power_level: int
    hp: int
    max_hp: int
    description: str
    image_base64: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class Character(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    race: str
    character_class: str
    strength: int
    speed: int
    ki_power: int
    defense: int
    agility: int
    power_level: int
    level: int = 1
    experience: int = 0
    gold: int = 1000
    hp: int = 1000
    max_hp: int = 1000
    ki: int = 100
    max_ki: int = 100
    equipped_weapon: Optional[str] = None
    equipped_armor: Optional[str] = None
    equipped_accessory: Optional[str] = None
    learned_skills: List[str] = []
    transformation: Optional[str] = None
    wins: int = 0
    losses: int = 0
    rank_points: int = 0
    image_base64: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class CharacterCreate(BaseModel):
    name: str
    race: str
    character_class: str
    strength: int
    speed: int
    ki_power: int
    defense: int
    agility: int

class Mission(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    name: str
    mission_type: str
    difficulty: str
    enemy_power_level: int
    enemy_name: str
    enemy_type: str
    enemy_image_base64: Optional[str] = None
    reward_gold: int
    reward_exp: int
    description: str
    completed: bool = False

class BattleResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    character_id: str
    opponent_name: str
    opponent_image_base64: Optional[str] = None
    result: str
    damage_dealt: int
    damage_taken: int
    gold_earned: int
    exp_earned: int
    battle_type: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class BattleRequest(BaseModel):
    character_id: str
    opponent_type: str
    opponent_id: Optional[str] = None
    mission_id: Optional[str] = None
    battle_type: str = "arena"

@api_router.get("/")
async def root():
    return {"message": "Universe Warriors API"}

# Character Endpoints
@api_router.post("/characters", response_model=Character)
async def create_character(input: CharacterCreate):
    try:
        power_level = int(
            input.strength * 2 + 
            input.speed * 2 + 
            input.ki_power * 3 + 
            input.defense * 1.5 + 
            input.agility * 1.5
        )
        
        prompt = f"Anime style warrior character, {input.race} race, {input.character_class} class, powerful and dynamic pose, energy aura, detailed manga art style, vibrant colors"
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        image_base64 = None
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
        
        character_dict = input.model_dump()
        character_dict['power_level'] = int(power_level)
        character_dict['image_base64'] = image_base64
        character_dict['hp'] = 1000 + (input.defense * 10)
        character_dict['max_hp'] = 1000 + (input.defense * 10)
        character_dict['ki'] = 100 + (input.ki_power * 2)
        character_dict['max_ki'] = 100 + (input.ki_power * 2)
        character_obj = Character(**character_dict)
        
        doc = character_obj.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        
        await db.characters.insert_one(doc)
        return character_obj
    except Exception as e:
        logging.error(f"Error creating character: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Failed to create character: {str(e)}")

@api_router.get("/characters", response_model=List[Character])
async def get_characters():
    characters = await db.characters.find({}, {"_id": 0}).to_list(1000)
    
    for char in characters:
        if isinstance(char['created_at'], str):
            char['created_at'] = datetime.fromisoformat(char['created_at'])
    
    return characters

@api_router.get("/characters/{character_id}", response_model=Character)
async def get_character(character_id: str):
    character = await db.characters.find_one({"id": character_id}, {"_id": 0})
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    if isinstance(character['created_at'], str):
        character['created_at'] = datetime.fromisoformat(character['created_at'])
    
    return character

@api_router.delete("/characters/{character_id}")
async def delete_character(character_id: str):
    result = await db.characters.delete_one({"id": character_id})
    
    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Character not found")
    
    return {"message": "Character deleted successfully"}

@api_router.put("/characters/{character_id}", response_model=Character)
async def update_character(character_id: str, character: Character):
    doc = character.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    result = await db.characters.update_one(
        {"id": character_id},
        {"$set": doc}
    )
    
    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Character not found")
    
    return character

# Generate Enemy
async def generate_enemy(power_level: int, enemy_template: dict = None):
    if not enemy_template:
        enemy_template = random.choice(ENEMY_TYPES)
    
    # Check if enemy already exists in cache
    cached_enemy = await db.enemies.find_one({"name": enemy_template["name"]}, {"_id": 0})
    
    if cached_enemy:
        cached_enemy['power_level'] = power_level
        cached_enemy['hp'] = power_level * 2
        cached_enemy['max_hp'] = power_level * 2
        if isinstance(cached_enemy.get('created_at'), str):
            cached_enemy['created_at'] = datetime.fromisoformat(cached_enemy['created_at'])
        return EnemyCharacter(**cached_enemy)
    
    # Generate new enemy with AI image
    try:
        prompt = f"Anime style enemy character, {enemy_template['description']}, menacing battle pose, detailed manga art style, dark atmospheric lighting"
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        image_base64 = None
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
        
        enemy = EnemyCharacter(
            name=enemy_template["name"],
            enemy_type=enemy_template["name"],
            power_level=power_level,
            hp=power_level * 2,
            max_hp=power_level * 2,
            description=enemy_template["description"],
            image_base64=image_base64
        )
        
        # Cache enemy
        doc = enemy.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.enemies.insert_one(doc)
        
        return enemy
    except Exception as e:
        logging.error(f"Error generating enemy: {str(e)}")
        # Return enemy without image on error
        return EnemyCharacter(
            name=enemy_template["name"],
            enemy_type=enemy_template["name"],
            power_level=power_level,
            hp=power_level * 2,
            max_hp=power_level * 2,
            description=enemy_template["description"]
        )

# Battle System
@api_router.post("/battle", response_model=BattleResult)
async def start_battle(battle_req: BattleRequest):
    character = await db.characters.find_one({"id": battle_req.character_id}, {"_id": 0})
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    # Initialize missing fields for older characters
    if 'wins' not in character:
        character['wins'] = 0
    if 'losses' not in character:
        character['losses'] = 0
    if 'rank_points' not in character:
        character['rank_points'] = 0
    if 'gold' not in character:
        character['gold'] = 1000
    if 'experience' not in character:
        character['experience'] = 0
    if 'level' not in character:
        character['level'] = 1
    if 'max_hp' not in character:
        character['max_hp'] = 1000
    if 'max_ki' not in character:
        character['max_ki'] = 100
    
    # Get or create opponent
    opponent_image = None
    if battle_req.mission_id:
        # Mission battle - get enemy from mission
        mission = await db.missions.find_one({"id": battle_req.mission_id}, {"_id": 0})
        if mission:
            opponent_name = mission['enemy_name']
            opponent_power = mission['enemy_power_level']
            opponent_image = mission.get('enemy_image_base64')
        else:
            raise HTTPException(status_code=404, detail="Mission not found")
    elif battle_req.opponent_type == "ai":
        # Generate random AI enemy
        enemy = await generate_enemy(character['power_level'] + random.randint(-100, 100))
        opponent_name = enemy.name
        opponent_power = enemy.power_level
        opponent_image = enemy.image_base64
    else:
        opponent = await db.characters.find_one({"id": battle_req.opponent_id}, {"_id": 0})
        if not opponent:
            raise HTTPException(status_code=404, detail="Opponent not found")
        opponent_name = opponent['name']
        opponent_power = opponent['power_level']
        opponent_image = opponent.get('image_base64')
    
    # Battle simulation
    char_power = character['power_level'] + random.randint(0, 100)
    opp_power = opponent_power + random.randint(0, 100)
    
    damage_dealt = char_power + random.randint(50, 200)
    damage_taken = opp_power + random.randint(50, 200)
    
    result = "win" if char_power > opp_power else "loss"
    
    # Calculate rewards
    if result == "win":
        gold_earned = random.randint(100, 300)
        exp_earned = random.randint(50, 150)
        character['wins'] += 1
        character['rank_points'] += 10
    else:
        gold_earned = random.randint(20, 50)
        exp_earned = random.randint(10, 30)
        character['losses'] += 1
        character['rank_points'] = max(0, character['rank_points'] - 5)
    
    # Update character
    character['gold'] += gold_earned
    character['experience'] += exp_earned
    
    # Level up check
    exp_needed = character['level'] * 100
    if character['experience'] >= exp_needed:
        character['level'] += 1
        character['experience'] = 0
        character['power_level'] += 50
        character['max_hp'] += 100
        character['max_ki'] += 10
    
    character['hp'] = character['max_hp']
    character['ki'] = character['max_ki']
    
    # Save updated character
    if isinstance(character['created_at'], str):
        character['created_at'] = datetime.fromisoformat(character['created_at'])
    
    char_update = character.copy()
    char_update['created_at'] = char_update['created_at'].isoformat()
    
    await db.characters.update_one(
        {"id": battle_req.character_id},
        {"$set": char_update}
    )
    
    # Create battle result
    battle_result = BattleResult(
        character_id=battle_req.character_id,
        opponent_name=opponent_name,
        opponent_image_base64=opponent_image,
        result=result,
        damage_dealt=damage_dealt,
        damage_taken=damage_taken,
        gold_earned=gold_earned,
        exp_earned=exp_earned,
        battle_type=battle_req.battle_type
    )
    
    # Save battle history
    doc = battle_result.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.battle_history.insert_one(doc)
    
    return battle_result

# Missions
@api_router.get("/missions", response_model=List[Mission])
async def get_missions():
    count = await db.missions.count_documents({})
    if count == 0:
        # Generate missions with enemies
        mission_templates = [
            {"name": "Training Day", "type": "training", "difficulty": "easy", "power": 300, "gold": 100, "exp": 50, "desc": "Basic training against a rookie warrior", "enemy_idx": 0},
            {"name": "Forest Invaders", "type": "story", "difficulty": "medium", "power": 500, "gold": 200, "exp": 100, "desc": "Defend the forest from invaders", "enemy_idx": 1},
            {"name": "Tournament Qualifier", "type": "side", "difficulty": "medium", "power": 600, "gold": 300, "exp": 150, "desc": "Qualify for the grand tournament", "enemy_idx": 2},
            {"name": "Shadow Boss", "type": "story", "difficulty": "hard", "power": 1000, "gold": 500, "exp": 300, "desc": "Defeat the mysterious shadow warrior", "enemy_idx": 0},
            {"name": "Ultimate Challenge", "type": "training", "difficulty": "extreme", "power": 2000, "gold": 1000, "exp": 500, "desc": "Face the ultimate warrior", "enemy_idx": 9},
        ]
        
        for template in mission_templates:
            enemy_template = ENEMY_TYPES[template["enemy_idx"]]
            enemy = await generate_enemy(template["power"], enemy_template)
            
            mission = Mission(
                name=template["name"],
                mission_type=template["type"],
                difficulty=template["difficulty"],
                enemy_power_level=template["power"],
                enemy_name=enemy.name,
                enemy_type=enemy.enemy_type,
                enemy_image_base64=enemy.image_base64,
                reward_gold=template["gold"],
                reward_exp=template["exp"],
                description=template["desc"]
            )
            
            doc = mission.model_dump()
            await db.missions.insert_one(doc)
    
    missions = await db.missions.find({}, {"_id": 0}).to_list(100)
    return missions

# Shop - Equipment
@api_router.get("/shop/equipment", response_model=List[Equipment])
async def get_shop_equipment():
    count = await db.equipment.count_documents({})
    if count == 0:
        equipment = [
            Equipment(name="Iron Sword", equipment_type="weapon", power_boost=50, defense_boost=0, price=200, description="A basic iron sword"),
            Equipment(name="Steel Blade", equipment_type="weapon", power_boost=100, defense_boost=0, price=500, description="A sharp steel blade"),
            Equipment(name="Legendary Katana", equipment_type="weapon", power_boost=300, defense_boost=0, price=2000, description="A legendary katana with immense power"),
            Equipment(name="Leather Armor", equipment_type="armor", power_boost=0, defense_boost=50, price=200, description="Basic leather protection"),
            Equipment(name="Steel Armor", equipment_type="armor", power_boost=0, defense_boost=150, price=600, description="Heavy steel armor"),
            Equipment(name="Power Ring", equipment_type="accessory", power_boost=100, defense_boost=50, price=800, description="A ring that enhances all abilities"),
        ]
        
        for item in equipment:
            doc = item.model_dump()
            await db.equipment.insert_one(doc)
    
    equipment = await db.equipment.find({}, {"_id": 0}).to_list(100)
    return equipment

@api_router.post("/shop/buy/{character_id}/{equipment_id}")
async def buy_equipment(character_id: str, equipment_id: str):
    character = await db.characters.find_one({"id": character_id}, {"_id": 0})
    equipment = await db.equipment.find_one({"id": equipment_id}, {"_id": 0})
    
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    if not equipment:
        raise HTTPException(status_code=404, detail="Equipment not found")
    
    if character['gold'] < equipment['price']:
        raise HTTPException(status_code=400, detail="Not enough gold")
    
    character['gold'] -= equipment['price']
    
    if equipment['equipment_type'] == 'weapon':
        character['equipped_weapon'] = equipment_id
    elif equipment['equipment_type'] == 'armor':
        character['equipped_armor'] = equipment_id
    else:
        character['equipped_accessory'] = equipment_id
    
    character['power_level'] += equipment['power_boost']
    
    if isinstance(character['created_at'], str):
        character['created_at'] = datetime.fromisoformat(character['created_at'])
    
    char_update = character.copy()
    char_update['created_at'] = char_update['created_at'].isoformat()
    
    await db.characters.update_one(
        {"id": character_id},
        {"$set": char_update}
    )
    
    return {"message": "Equipment purchased successfully", "remaining_gold": character['gold']}

# Leaderboard
@api_router.get("/leaderboard")
async def get_leaderboard():
    characters = await db.characters.find({}, {"_id": 0}).sort("rank_points", -1).limit(10).to_list(10)
    
    for char in characters:
        if isinstance(char.get('created_at'), str):
            char['created_at'] = datetime.fromisoformat(char['created_at'])
    
    return characters

# Battle History
@api_router.get("/battle-history/{character_id}")
async def get_battle_history(character_id: str):
    battles = await db.battle_history.find({"character_id": character_id}, {"_id": 0}).sort("timestamp", -1).limit(20).to_list(20)
    
    for battle in battles:
        if isinstance(battle['timestamp'], str):
            battle['timestamp'] = datetime.fromisoformat(battle['timestamp'])
    
    return battles

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()