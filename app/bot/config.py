from pydantic_settings import BaseSettings, SettingsConfigDict


class BotSettings(BaseSettings):
    bot_token: str
    api_url: str = "http://localhost:8000"

    
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")


bot_settings = BotSettings()