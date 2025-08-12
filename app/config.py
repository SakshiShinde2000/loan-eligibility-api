import os
from dotenv import load_dotenv

# Determine environment
ENV = os.getenv("APP_ENV", "dev")

# Load environment-specific .env file
if ENV == "prod":
    load_dotenv(".env.prod")
else:
    load_dotenv(".env.local")  # default to .env.local for local dev

class Config:
    API_SECRET_KEY = os.getenv("API_SECRET_KEY")
    DATABASE_URL = os.getenv("DATABASE_URL")

class DevConfig(Config):
    DEBUG = True

class ProdConfig(Config):
    DEBUG = False
