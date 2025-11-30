from fastapi import FastAPI, APIRouter, HTTPException
from dotenv import load_dotenv
from starlette.middleware.cors import CORSMiddleware
from motor.motor_asyncio import AsyncIOMotorClient
import os
import logging
from pathlib import Path
from pydantic import BaseModel, Field, ConfigDict
from typing import List, Optional, Dict
import uuid
from datetime import datetime, timezone
import base64
import random
from emergentintegrations.llm.openai.image_generation import OpenAIImageGeneration

ROOT_DIR = Path(__file__).parent
load_dotenv(ROOT_DIR / '.env')

mongo_url = os.environ['MONGO_URL']
client = AsyncIOMotorClient(mongo_url)
db = client[os.environ['DB_NAME']]

app = FastAPI()
api_router = APIRouter(prefix="/api")

api_key = os.environ.get('EMERGENT_LLM_KEY', '')
image_gen = OpenAIImageGeneration(api_key=api_key)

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

ZONES = [
    {"name": "Shadow Realm", "enemies": [0, 5], "encounter_rate": 0.7, "min_level": 1},
    {"name": "Forest of Trials", "enemies": [1], "encounter_rate": 0.6, "min_level": 1},
    {"name": "Volcanic Plains", "enemies": [2], "encounter_rate": 0.8, "min_level": 3},
    {"name": "Frozen Wasteland", "enemies": [3], "encounter_rate": 0.7, "min_level": 5},
    {"name": "Thunder Peaks", "enemies": [4], "encounter_rate": 0.6, "min_level": 7},
    {"name": "Crystal Caverns", "enemies": [6], "encounter_rate": 0.5, "min_level": 10},
    {"name": "Void Dimension", "enemies": [5, 9], "encounter_rate": 0.9, "min_level": 15},
]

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
    ki: int = 50
    max_ki: int = 50
    attack: int = 50
    defense: int = 30
    speed: int = 40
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

class TurnAction(BaseModel):
    action_type: str  # attack, special, defend, item
    target_id: Optional[str] = None
    skill_id: Optional[str] = None
    item_id: Optional[str] = None

class CombatLog(BaseModel):
    turn: int
    actor: str
    action: str
    target: str
    damage: int = 0
    message: str

class BattleState(BaseModel):
    model_config = ConfigDict(extra="ignore")
    
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    character_id: str
    character_hp: int
    character_ki: int
    enemies: List[Dict]
    current_turn: int = 0
    turn_order: List[str] = []
    combat_log: List[Dict] = []
    battle_status: str = "active"  # active, won, lost
    battle_type: str = "encounter"
    zone_name: Optional[str] = None
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

class EncounterRequest(BaseModel):
    character_id: str
    zone_name: str

class TurnActionRequest(BaseModel):
    battle_id: str
    action: TurnAction

class BattleResult(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()))
    character_id: str
    opponent_name: str
    opponent_image_base64: Optional[str] = None
    result: str
    total_turns: int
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

# Create database indexes on startup
@app.on_event("startup")
async def create_indexes():
    try:
        # Index for leaderboard sorting
        await db.characters.create_index([("rank_points", -1)])
        # Compound index for battle history
        await db.battle_history.create_index([("character_id", 1), ("timestamp", -1)])
        logging.info("Database indexes created successfully")
    except Exception as e:
        logging.error(f"Error creating indexes: {str(e)}")

@api_router.get("/")
async def root():
    return {"message": "Universe Warriors API - Turn-Based Combat"}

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
    # Optimized with pagination limit
    characters = await db.characters.find({}, {"_id": 0}).limit(100).to_list(100)
    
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
    
    cached_enemy = await db.enemies.find_one({"name": enemy_template["name"]}, {"_id": 0})
    
    if cached_enemy:
        enemy_data = cached_enemy.copy()
        enemy_data['power_level'] = power_level
        enemy_data['hp'] = power_level * 3
        enemy_data['max_hp'] = power_level * 3
        enemy_data['attack'] = power_level // 2
        enemy_data['defense'] = power_level // 3
        enemy_data['speed'] = power_level // 2
        if isinstance(enemy_data.get('created_at'), str):
            enemy_data['created_at'] = datetime.fromisoformat(enemy_data['created_at'])
        return EnemyCharacter(**enemy_data)
    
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
            hp=power_level * 3,
            max_hp=power_level * 3,
            attack=power_level // 2,
            defense=power_level // 3,
            speed=power_level // 2,
            description=enemy_template["description"],
            image_base64=image_base64
        )
        
        doc = enemy.model_dump()
        doc['created_at'] = doc['created_at'].isoformat()
        await db.enemies.insert_one(doc)
        
        return enemy
    except Exception as e:
        logging.error(f"Error generating enemy: {str(e)}")
        return EnemyCharacter(
            name=enemy_template["name"],
            enemy_type=enemy_template["name"],
            power_level=power_level,
            hp=power_level * 3,
            max_hp=power_level * 3,
            attack=power_level // 2,
            defense=power_level // 3,
            speed=power_level // 2,
            description=enemy_template["description"]
        )

# Zones
@api_router.get("/zones")
async def get_zones():
    return ZONES

# Turn-Based Battle - Start Encounter
@api_router.post("/encounter/start")
async def start_encounter(request: EncounterRequest):
    character = await db.characters.find_one({"id": request.character_id}, {"_id": 0})
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
    # Initialize fields
    if 'hp' not in character or character['hp'] <= 0:
        character['hp'] = character.get('max_hp', 1000)
    if 'ki' not in character:
        character['ki'] = character.get('max_ki', 100)
    
    # Find zone
    zone = next((z for z in ZONES if z['name'] == request.zone_name), None)
    if not zone:
        raise HTTPException(status_code=404, detail="Zone not found")
    
    # Generate enemies
    num_enemies = random.randint(1, 2)
    enemies = []
    
    for _ in range(num_enemies):
        enemy_idx = random.choice(zone['enemies'])
        enemy_template = ENEMY_TYPES[enemy_idx]
        base_power = character['power_level']
        enemy_power = base_power + random.randint(-50, 50)
        
        enemy = await generate_enemy(enemy_power, enemy_template)
        enemies.append(enemy.model_dump())
    
    # Determine turn order based on speed
    turn_order = []
    turn_order.append({"id": character['id'], "speed": character['speed'], "type": "player"})
    
    for enemy in enemies:
        turn_order.append({"id": enemy['id'], "speed": enemy['speed'], "type": "enemy"})
    
    turn_order.sort(key=lambda x: x['speed'], reverse=True)
    turn_order_ids = [t['id'] for t in turn_order]
    
    # Create battle state
    battle_state = BattleState(
        character_id=request.character_id,
        character_hp=character['hp'],
        character_ki=character['ki'],
        enemies=[{**e, 'created_at': e['created_at'].isoformat() if isinstance(e['created_at'], datetime) else e['created_at']} for e in enemies],
        turn_order=turn_order_ids,
        zone_name=request.zone_name,
        battle_type="encounter"
    )
    
    doc = battle_state.model_dump()
    doc['created_at'] = doc['created_at'].isoformat()
    
    await db.battles.insert_one(doc)
    
    return battle_state

# Turn-Based Battle - Execute Turn
@api_router.post("/encounter/turn")
async def execute_turn(request: TurnActionRequest):
    battle = await db.battles.find_one({"id": request.battle_id}, {"_id": 0})
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")
    
    if battle['battle_status'] != 'active':
        raise HTTPException(status_code=400, detail="Battle is not active")
    
    character = await db.characters.find_one({"id": battle['character_id']}, {"_id": 0})
    
    # Process player action
    action = request.action
    current_turn_id = battle['turn_order'][battle['current_turn'] % len(battle['turn_order'])]
    
    logs = []
    
    if current_turn_id == character['id']:
        # Player turn
        if action.action_type == "attack":
            target = next((e for e in battle['enemies'] if e['id'] == action.target_id), None)
            if target and target['hp'] > 0:
                damage = max(1, character['strength'] * 2 - target['defense'])
                target['hp'] = max(0, target['hp'] - damage)
                
                logs.append({
                    "turn": battle['current_turn'],
                    "actor": character['name'],
                    "action": "Attack",
                    "target": target['name'],
                    "damage": damage,
                    "message": f"{character['name']} attacks {target['name']} for {damage} damage!"
                })
                
                if target['hp'] <= 0:
                    logs.append({
                        "turn": battle['current_turn'],
                        "actor": "System",
                        "action": "Defeated",
                        "target": target['name'],
                        "damage": 0,
                        "message": f"{target['name']} has been defeated!"
                    })
        
        elif action.action_type == "special":
            if battle['character_ki'] >= 20:
                target = next((e for e in battle['enemies'] if e['id'] == action.target_id), None)
                if target and target['hp'] > 0:
                    damage = max(1, character['ki_power'] * 3 - target['defense'])
                    target['hp'] = max(0, target['hp'] - damage)
                    battle['character_ki'] -= 20
                    
                    logs.append({
                        "turn": battle['current_turn'],
                        "actor": character['name'],
                        "action": "Special Attack",
                        "target": target['name'],
                        "damage": damage,
                        "message": f"{character['name']} uses Special Attack on {target['name']} for {damage} damage!"
                    })
        
        elif action.action_type == "defend":
            battle['character_ki'] = min(character['max_ki'], battle['character_ki'] + 10)
            logs.append({
                "turn": battle['current_turn'],
                "actor": character['name'],
                "action": "Defend",
                "target": character['name'],
                "damage": 0,
                "message": f"{character['name']} takes a defensive stance and recovers 10 Ki!"
            })
    
    # Enemy turns
    for enemy in battle['enemies']:
        if enemy['hp'] > 0:
            # Simple AI: 70% attack, 30% special if has ki
            if random.random() < 0.7 or enemy['ki'] < 15:
                damage = max(1, enemy['attack'] - character['defense'])
                battle['character_hp'] = max(0, battle['character_hp'] - damage)
                
                logs.append({
                    "turn": battle['current_turn'],
                    "actor": enemy['name'],
                    "action": "Attack",
                    "target": character['name'],
                    "damage": damage,
                    "message": f"{enemy['name']} attacks {character['name']} for {damage} damage!"
                })
            else:
                damage = max(1, enemy['attack'] * 2 - character['defense'])
                battle['character_hp'] = max(0, battle['character_hp'] - damage)
                enemy['ki'] -= 15
                
                logs.append({
                    "turn": battle['current_turn'],
                    "actor": enemy['name'],
                    "action": "Special Attack",
                    "target": character['name'],
                    "damage": damage,
                    "message": f"{enemy['name']} uses Special Attack for {damage} damage!"
                })
    
    battle['combat_log'].extend(logs)
    battle['current_turn'] += 1
    
    # Check win/loss conditions
    all_enemies_defeated = all(e['hp'] <= 0 for e in battle['enemies'])
    player_defeated = battle['character_hp'] <= 0
    
    if all_enemies_defeated:
        battle['battle_status'] = 'won'
        # Award rewards
        gold_earned = sum(e['power_level'] for e in battle['enemies']) * 2
        exp_earned = sum(e['power_level'] for e in battle['enemies'])
        
        character['gold'] = character.get('gold', 1000) + gold_earned
        character['experience'] = character.get('experience', 0) + exp_earned
        character['wins'] = character.get('wins', 0) + 1
        
        # Level up check
        exp_needed = character['level'] * 100
        if character['experience'] >= exp_needed:
            character['level'] += 1
            character['experience'] = 0
            character['power_level'] += 50
            character['max_hp'] += 100
            character['max_ki'] += 10
        
        # Update character
        char_update = character.copy()
        if isinstance(char_update['created_at'], str):
            char_update['created_at'] = char_update['created_at']
        else:
            char_update['created_at'] = char_update['created_at'].isoformat()
        
        await db.characters.update_one(
            {"id": character['id']},
            {"$set": char_update}
        )
        
        logs.append({
            "turn": battle['current_turn'],
            "actor": "System",
            "action": "Victory",
            "target": "",
            "damage": 0,
            "message": f"Victory! Earned {gold_earned} gold and {exp_earned} EXP!"
        })
    
    elif player_defeated:
        battle['battle_status'] = 'lost'
        character['losses'] = character.get('losses', 0) + 1
        
        char_update = character.copy()
        if isinstance(char_update['created_at'], str):
            char_update['created_at'] = char_update['created_at']
        else:
            char_update['created_at'] = char_update['created_at'].isoformat()
        
        await db.characters.update_one(
            {"id": character['id']},
            {"$set": char_update}
        )
        
        logs.append({
            "turn": battle['current_turn'],
            "actor": "System",
            "action": "Defeat",
            "target": "",
            "damage": 0,
            "message": "You have been defeated..."
        })
    
    # Update battle
    if isinstance(battle['created_at'], str):
        battle['created_at'] = battle['created_at']
    else:
        battle['created_at'] = battle['created_at'].isoformat()
    
    await db.battles.update_one(
        {"id": request.battle_id},
        {"$set": battle}
    )
    
    return battle

# Get Battle State
@api_router.get("/encounter/{battle_id}")
async def get_battle_state(battle_id: str):
    battle = await db.battles.find_one({"id": battle_id}, {"_id": 0})
    if not battle:
        raise HTTPException(status_code=404, detail="Battle not found")
    return battle

# Classic Battle System (keeping for compatibility)
@api_router.post("/battle", response_model=BattleResult)
async def start_battle(battle_req: BattleRequest):
    character = await db.characters.find_one({"id": battle_req.character_id}, {"_id": 0})
    if not character:
        raise HTTPException(status_code=404, detail="Character not found")
    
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
    
    opponent_image = None
    if battle_req.mission_id:
        mission = await db.missions.find_one({"id": battle_req.mission_id}, {"_id": 0})
        if mission:
            opponent_name = mission['enemy_name']
            opponent_power = mission['enemy_power_level']
            opponent_image = mission.get('enemy_image_base64')
        else:
            raise HTTPException(status_code=404, detail="Mission not found")
    elif battle_req.opponent_type == "ai":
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
    
    char_power = character['power_level'] + random.randint(0, 100)
    opp_power = opponent_power + random.randint(0, 100)
    
    damage_dealt = char_power + random.randint(50, 200)
    damage_taken = opp_power + random.randint(50, 200)
    
    result = "win" if char_power > opp_power else "loss"
    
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
    
    character['gold'] += gold_earned
    character['experience'] += exp_earned
    
    exp_needed = character['level'] * 100
    if character['experience'] >= exp_needed:
        character['level'] += 1
        character['experience'] = 0
        character['power_level'] += 50
        character['max_hp'] += 100
        character['max_ki'] += 10
    
    character['hp'] = character['max_hp']
    character['ki'] = character['max_ki']
    
    if isinstance(character['created_at'], str):
        character['created_at'] = datetime.fromisoformat(character['created_at'])
    
    char_update = character.copy()
    char_update['created_at'] = char_update['created_at'].isoformat()
    
    await db.characters.update_one(
        {"id": battle_req.character_id},
        {"$set": char_update}
    )
    
    battle_result = BattleResult(
        character_id=battle_req.character_id,
        opponent_name=opponent_name,
        opponent_image_base64=opponent_image,
        result=result,
        total_turns=random.randint(3, 8),
        damage_dealt=damage_dealt,
        damage_taken=damage_taken,
        gold_earned=gold_earned,
        exp_earned=exp_earned,
        battle_type=battle_req.battle_type
    )
    
    doc = battle_result.model_dump()
    doc['timestamp'] = doc['timestamp'].isoformat()
    await db.battle_history.insert_one(doc)
    
    return battle_result

# Missions
@api_router.get("/missions", response_model=List[Mission])
async def get_missions():
    count = await db.missions.count_documents({})
    if count == 0:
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