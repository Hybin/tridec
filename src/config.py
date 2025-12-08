from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    # Discord Bot
    discord_bot_token: str

    # OpenAI
    openai_api_key: str
    openai_base_url: str = "https://ark.cn-beijing.volces.com/api/v3"
    openai_model: str = "doubao-seed-1-6-thinking-250715"
    
    # TradingView Forwarding
    tradingview_discord_webhook_url: str
    
    # Security
    secret_key: str = "change-me-in-production-to-a-long-random-string"
    public_base_url: str = "http://localhost:8000"
    
    # Forum Auto-Reply
    target_forum_channel_id: int
    system_prompt: str = "You are a helpful trading assistant."

    # Server Configuration
    guide_id: int
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False

    tridec_host_url: str

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

settings = Settings()
