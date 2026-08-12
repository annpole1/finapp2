import os


class Settings:
    SECRET_KEY: str = os.getenv("SECRET_KEY", "diploma-secret-key-change-me")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 7
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///./finapp.db")


settings = Settings()
