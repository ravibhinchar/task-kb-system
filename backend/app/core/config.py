from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    database_url: str = "mysql+pymysql://appuser:app_pass123@localhost:3306/task_kb_system"
    jwt_secret_key: str = "dev-secret-change-me"
    jwt_algorithm: str = "HS256"
    access_token_expire_minutes: int = 120
    upload_dir: str = "storage/uploads"

    class Config:
        env_file = ".env"


settings = Settings()
