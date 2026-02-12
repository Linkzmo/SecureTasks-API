import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.core.config import settings

db_url = settings.database_url
if os.getenv("RUNNING_IN_DOCKER") == "1" and settings.database_url_docker:
    db_url = settings.database_url_docker

engine = create_engine(
    db_url,
    pool_pre_ping=True,
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
