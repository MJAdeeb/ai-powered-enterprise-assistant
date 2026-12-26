
import os
from pathlib import Path
from dotenv import load_dotenv

# Project root directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Load environment variables
load_dotenv(BASE_DIR / ".env")

# Application settings
APP_NAME = "Enterprise Knowledge and Data Assistant"
APP_VERSION = "1.0.0"

# LLM settings
LLM_PROVIDER = os.getenv("LLM_PROVIDER", "ollama")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5:3b")
CLAUDE_MODEL = os.getenv("CLAUDE_MODEL", "")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

# Embedding settings
EMBEDDING_MODEL = "nomic-embed-text"

# Database settings
CHROMA_DB_PATH = BASE_DIR / "database" / "chroma_db"
SQLITE_DB_PATH = BASE_DIR / "database" / "company.db"

# Document settings
DOCUMENTS_PATH = BASE_DIR / "data" / "documents"

