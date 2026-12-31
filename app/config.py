import os
from dotenv import load_dotenv

# Load environment variables from project root .env
load_dotenv()

# ERP configuration
ERP_BASE_URL = os.getenv(
    "ERP_BASE_URL",
    "http://127.0.0.1:8001"
)

REQUEST_TIMEOUT = int(
    os.getenv("REQUEST_TIMEOUT", "10")
)

# Ollama configuration
OLLAMA_URL = os.getenv(
    "OLLAMA_URL",
    "http://localhost:11434"
)

MODEL_NAME = os.getenv(
    "MODEL_NAME",
    "qwen2.5:0.5b"
)

LLM_REQUEST_TIMEOUT = int(
    os.getenv("LLM_REQUEST_TIMEOUT", "120")
)

# JWT Security Configuration
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")

JWT_ALGORITHM = os.getenv(
    "JWT_ALGORITHM",
    "HS256"
)

JWT_ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("JWT_ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

# OAuth 2.0 Client Configuration
OAUTH_CLIENT_ID = os.getenv("OAUTH_CLIENT_ID")

OAUTH_CLIENT_SECRET = os.getenv("OAUTH_CLIENT_SECRET")

OAUTH_CLIENT_ROLE = os.getenv(
    "OAUTH_CLIENT_ROLE",
    "AI_USER"
)