from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    app_env: str = "dev"
    max_patch_retries: int = 2
    future_agi_api_key: str = ""
    future_agi_project: str = "traceguard-ai-open-innovation"
    omega_api_key: str = ""
    openai_api_key: str = ""
    model_name: str = "gpt-4o-mini"


settings = Settings()
