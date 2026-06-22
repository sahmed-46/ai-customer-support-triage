import os
from dotenv import load_dotenv

load_dotenv()


OPENROUTER_API_KEY = os.getenv("OPENROUTER_API_KEY")

OPENROUTER_BASE_URL = os.getenv(
    "OPENROUTER_BASE_URL",
    "https://openrouter.ai/api/v1"
)

OPENROUTER_MODEL = os.getenv(
    "OPENROUTER_MODEL",
    "openai/gpt-4o-mini"
)

APP_SITE_URL = os.getenv(
    "APP_SITE_URL",
    "http://localhost:8501"
)

APP_SITE_NAME = os.getenv(
    "APP_SITE_NAME",
    "AI Customer Support Case Triage"
)

TEMPERATURE = 0


def validate_config() -> None:
    if not OPENROUTER_API_KEY:
        raise ValueError(
            "OPENROUTER_API_KEY is missing. Please add it to your .env file."
        )