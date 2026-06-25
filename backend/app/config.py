from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    openai_api_key: str
    google_client_id: str
    google_client_secret: str
    google_redirect_uri: str = "http://localhost:8000/auth/callback"
    slack_bot_token: str = ""
    slack_channel_id: str = ""
    telegram_bot_token: str = ""
    telegram_chat_id: str = ""
    database_url: str = ""
    app_env: str = "development"

    class Config:
        env_file = ".env"

settings = Settings()
