"""MongoDB connection (Move Field: client and db moved out of server.py)."""
from motor.motor_asyncio import AsyncIOMotorClient

from app.config import Config

client = AsyncIOMotorClient(Config.MONGO_URL)
db = client[Config.DB_NAME]
