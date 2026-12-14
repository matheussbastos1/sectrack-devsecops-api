import os
from dotenv import load_dotenv

load_dotenv()

def get_app_env() -> str:
    return os.getenv("APP_ENV", "local")

def get_api_key() -> str:
    return os.getenv("API_KEY", "")

def get_database_path() -> str:
    raw_url = os.getenv("DATABASE_URL", "sqlite:///./sectrack.db")
    return raw_url.removeprefix("sqlite:///")
