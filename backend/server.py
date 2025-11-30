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

# Define Models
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

@api_router.get("/")
async def root():
    return {"message": "Universe Warriors API"}

@api_router.post("/characters", response_model=Character)
async def create_character(input: CharacterCreate):
    try:
        # Calculate power level
        power_level = (
            input.strength * 2 + 
            input.speed * 2 + 
            input.ki_power * 3 + 
            input.defense * 1.5 + 
            input.agility * 1.5
        )
        
        # Generate AI image
        prompt = f"Anime style warrior character, {input.race} race, {input.character_class} class, powerful and dynamic pose, energy aura, detailed manga art style, vibrant colors"
        
        images = await image_gen.generate_images(
            prompt=prompt,
            model="gpt-image-1",
            number_of_images=1
        )
        
        image_base64 = None
        if images and len(images) > 0:
            image_base64 = base64.b64encode(images[0]).decode('utf-8')
        
        # Create character object
        character_dict = input.model_dump()
        character_dict['power_level'] = int(power_level)
        character_dict['image_base64'] = image_base64
        character_obj = Character(**character_dict)
        
        # Save to database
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

# Include the router in the main app
app.include_router(api_router)

app.add_middleware(
    CORSMiddleware,
    allow_credentials=True,
    allow_origins=os.environ.get('CORS_ORIGINS', '*').split(','),
    allow_methods=["*"],
    allow_headers=["*"],
)

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

@app.on_event("shutdown")
async def shutdown_db_client():
    client.close()