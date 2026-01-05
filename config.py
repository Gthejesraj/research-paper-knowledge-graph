"""
Configuration file for Research Paper Knowledge Graph project
"""
import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Project paths
PROJECT_ROOT = Path(__file__).parent
DATA_DIR = PROJECT_ROOT / "data"
RAW_DATA_DIR = DATA_DIR / "raw"
PROCESSED_DATA_DIR = DATA_DIR / "processed"
NOTEBOOKS_DIR = PROJECT_ROOT / "notebooks"

# Ensure directories exist
RAW_DATA_DIR.mkdir(parents=True, exist_ok=True)
PROCESSED_DATA_DIR.mkdir(parents=True, exist_ok=True)

# Neo4j Configuration
NEO4J_URI = os.getenv("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.getenv("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.getenv("NEO4J_PASSWORD", "password123")

# ArXiv Configuration
ARXIV_CATEGORY = os.getenv("ARXIV_CATEGORY", "cs.LG")
MAX_PAPERS = int(os.getenv("MAX_PAPERS", "2000"))
START_YEAR = int(os.getenv("START_YEAR", "2022"))

# Embeddings Configuration
EMBEDDING_MODEL = os.getenv("EMBEDDING_MODEL", "sentence-transformers/allenai-specter")
BATCH_SIZE = int(os.getenv("BATCH_SIZE", "32"))

# Logging
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
