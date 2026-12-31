import os
from pathlib import Path
import dotenv

dotenv.load_dotenv(override=True)

ROOT_DIR = Path(__file__).resolve().parent.parent

RAW_DATA = ROOT_DIR / 'data' / 'raw' / 'sales.csv'
PROCESSED_DIR = ROOT_DIR / 'data' / 'processed'
PROCESSED_DATA = PROCESSED_DIR / 'sales_clean.csv'

OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")
OPENROUTER_MODEL = os.getenv("OPENROUTER_MODEL", "openrouter/free")

