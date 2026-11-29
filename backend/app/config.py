"""Application configuration (Extract Class: settings moved out of server.py)."""
import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
load_dotenv(ROOT_DIR / '.env')


class Config:
    MONGO_URL = os.environ['MONGO_URL']
    DB_NAME = os.environ['DB_NAME']
    SECRET_KEY = os.environ.get('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    ALGORITHM = "HS256"
    CORS_ORIGINS = os.environ.get('CORS_ORIGINS', '*').split(',')
