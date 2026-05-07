from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    bot_token: str
    wp_url: str
    wp_jwt_user: str
    wp_jwt_password: str
    admin_chat_id: int
    redis_url: str = "redis://localhost:6379/0"


settings = Settings()
