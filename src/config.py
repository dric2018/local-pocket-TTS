from dotenv import load_dotenv
load_dotenv() # Loading vars from .env

import os
import os.path as osp

from pathlib import Path
from pprint import pprint

def get_project_root() -> Path:
    """Finds the root by looking for a marker file."""
    current_path = Path(__file__).resolve()

    for parent in current_path.parents:
        if (parent / "pyproject.toml").exists() or (parent / ".git").exists():
            return parent

    return current_path.parent

class CFG:
    PROJECT_ROOT            = get_project_root()
    LOGS_DIR                = osp.join(PROJECT_ROOT, "logs")
    DATA_DIR                = osp.join(PROJECT_ROOT, "data")
    OUTPUT_DATA_DIR         = osp.join(DATA_DIR, "outputs")

    SEED_VAL                = 2026
    DEBUG_MODE              = True

    # model
    SAMPLE_RATE             = 24_000
    DEVICE_MAP              = "auto"
    API_PORT                = os.getenv("MODEL_PORT", 8000)
    STREAMING               = True
    DEFAULT_LANG            = "french_24l"
    DEFAULT_VOICE           = "estelle"
    # [
    # 'french_24l', 
    # 'portuguese', 
    # 'spanish', 
    # 'english', 
    # 'english_2026-04', 
    # 'german', 
    # 'italian_24l', 
    # 'spanish_24l', 
    # 'english_2026-01', 
    # 'german_24l', 
    # 'italian', 
    # 'portuguese_24l'
    # ]

    # app
    BASE_URL                = f"http://localhost:{API_PORT}" 
    OUTPUT_DIR_URL          = f"{BASE_URL}/static/" 


