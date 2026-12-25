"""Environment-backed settings.

Loads environment variables from the .env file and provides
a centralized configuration object for the application.
"""

# Dataclass helps create a configuration class without writing
# a manual __init__ method.
from dataclasses import dataclass

# Provides access to environment variables.
import os

# Loads variables from the .env file into the environment.
from dotenv import load_dotenv


# Load environment variables from the project's .env file.
load_dotenv()


@dataclass(frozen=True, slots=True)
class Settings:
    """Stores application configuration values.

    frozen=True prevents settings from being modified after creation.
    slots=True restricts attributes to those defined in this class.
    """

    # Apify API token used to access Apify services.
    # Returns an empty string if APIFY_TOKEN is not configured.
    apify_token: str = os.getenv("APIFY_TOKEN", "")

    # Optional Apify actor ID used by JobAPI to fetch job listings.
    # Example: "org/actor-name" from the Apify Store.
    apify_actor_id: str = os.getenv("APIFY_ACTOR_ID", "")

    # OpenAI API key used to access OpenAI services.
    # Returns an empty string if OPENAI_API_KEY is not configured.
    openai_api_key: str = os.getenv("OPENAI_API_KEY", "")

    # OpenAI model used to analyze resume text into structured job filters.
    openai_model: str = os.getenv("OPENAI_MODEL", "gpt-4o-mini")


# Create a single settings instance that can be imported
# and reused throughout the application.
settings = Settings()