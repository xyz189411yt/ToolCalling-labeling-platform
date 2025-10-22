from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    MONGODB_URL: str = "mongodb://localhost:27017"  # 默认值，实际使用 .env 文件配置
    DATABASE_NAME: str = "planning_labeling_system"
    
    class Config:
        env_file = "../.env"  # .env 文件位于 backend 目录下


settings = Settings()

