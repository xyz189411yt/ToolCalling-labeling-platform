from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"  # 默认值，实际使用 .env 文件配置
    DATABASE_NAME: str = "database"
    
    class Config:
        env_file = ".env"


settings = Settings()

