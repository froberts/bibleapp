import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# Use SQLite by default for local development, or DATABASE_URL for production
_db_url = os.getenv("DATABASE_URL")
if _db_url:
    DATABASE_URL = _db_url
else:
    # Default to SQLite in the app directory
    DB_PATH = Path(__file__).parent.parent / "bible.db"
    DATABASE_URL = f"sqlite:///{DB_PATH}"

SEED_DATABASE = os.getenv("SEED_DATABASE", "false").lower() == "true"  # Manual seed via /api/seed
