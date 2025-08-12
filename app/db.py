from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main.models import Base
from app.config import DevConfig, ProdConfig, ENV

config = ProdConfig() if ENV == "prod" else DevConfig()

engine = create_engine(config.DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)

def init_db():
    Base.metadata.create_all(bind=engine)
