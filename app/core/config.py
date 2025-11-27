import os
from dotenv import load_dotenv
from pydantic import BaseModel
from functools import lru_cache

load_dotenv()

class Settings(BaseModel):
    database_url: str

@lru_cache
def get_settings() -> Settings:
    DB_DRIVER = os.getenv("DB_DRIVER", "sqlite+aiosqlite")
    DB_PATH = os.getenv("DB_PATH", "./mini_crm.db")
    DATABASE_URL = f"{DB_DRIVER}:///{DB_PATH}"
    return Settings(
        database_url=DATABASE_URL
    )