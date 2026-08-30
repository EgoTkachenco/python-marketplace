from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    database_host: str
    database_port: int = 5432
    database_user: str
    database_password: str
    database_name: str

    database_pool_size: int = 5
    database_max_overflow: int = 10

    secret_key: str = "dev-secret-change-me"
    access_token_expire_minutes: int = 30

    log_level: str = "INFO"

    class Config:
        env_file = ".env"

    @property
    def database_url(self) -> str:
        return (
            f"postgresql+asyncpg://{self.database_user}:{self.database_password}"
            f"@{self.database_host}:{self.database_port}/{self.database_name}"
        )

settings = Settings()