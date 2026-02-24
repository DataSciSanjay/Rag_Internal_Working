import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
EMBEDDING_URL = os.getenv("EMBEDDING_URL")
LLM_URL = os.getenv("LLM_URL")
ENABLE_SUMMARY = os.getenv("ENABLE_SUMMARY", "false").lower() == "true"