from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # App
    app_name: str = "小兒科診所預約系統"
    frontend_url: str = "http://localhost:5173"
    secret_key: str = "change-this-in-production-very-secret-key"
    algorithm: str = "HS256"
    access_token_expire_hours: int = 8

    # Database
    database_url: str = "sqlite:///./data/clinic.db"

    # Email (optional — if not set, email sending is skipped)
    mail_username: str = ""
    mail_password: str = ""
    mail_from: str = ""
    mail_from_name: str = "民權院區兒超預約系統"
    mail_server: str = "smtp.gmail.com"
    mail_port: int = 587
    mail_starttls: bool = True
    mail_ssl_tls: bool = False
    mail_enabled: bool = False


settings = Settings()
