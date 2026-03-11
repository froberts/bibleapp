import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")  # None if not set - enables frontend-only mode
SEED_DATABASE = os.getenv("SEED_DATABASE", "false").lower() == "true"
