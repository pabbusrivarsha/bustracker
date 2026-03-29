import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv("SECRET_KEY", "changeme")
    DATABASE_URL = os.getenv("DATABASE_URL", "bus_tracker.db")
    GPS_UPDATE_INTERVAL = int(os.getenv("GPS_INTERVAL", 5))
    DEBUG = os.getenv("DEBUG", "false").lower() == "true"
