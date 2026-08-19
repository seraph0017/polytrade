import os
from pydantic_settings import BaseSettings
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

class Settings(BaseSettings):
    """
    Application configuration settings.
    Reads from environment variables or defaults.
    """
    # Project Info
    PROJECT_NAME: str = "Polymarket Quantitative Trading System"
    VERSION: str = "0.1.0"
    DEBUG: bool = False

    # Database - PostgreSQL
    POSTGRES_HOST: str = os.getenv("POSTGRES_HOST", "localhost")
    POSTGRES_PORT: int = int(os.getenv("POSTGRES_PORT", 5432))
    POSTGRES_DB: str = os.getenv("POSTGRES_DB", "polymarket")
    POSTGRES_USER: str = os.getenv("POSTGRES_USER", "admin")
    POSTGRES_PASSWORD: str = os.getenv("POSTGRES_PASSWORD", "admin_pass")

    # Database - InfluxDB
    INFLUXDB_URL: str = os.getenv("INFLUXDB_URL", "http://localhost:8086")
    INFLUXDB_TOKEN: str = os.getenv("INFLUXDB_TOKEN", "my-super-secret-auth-token")
    INFLUXDB_ORG: str = os.getenv("INFLUXDB_ORG", "my-org")
    INFLUXDB_BUCKET: str = os.getenv("INFLUXDB_BUCKET", "polymarket_ticks")

    # Polymarket API
    # 鉴权相关 - 必须通过环境变量注入，严禁硬编码
    POLYGON_RPC_URL: str = os.getenv("POLYGON_RPC_URL", "https://polygon-bor-rpc.publicnode.com")
    PRIVATE_KEY: str = os.getenv("PRIVATE_KEY", "")  # Wallet Private Key (Optional for Read-Only)
    POLYMARKET_ADDRESS: str = os.getenv("POLYMARKET_ADDRESS", "") # Public Address (For Read-Only)
    CLOB_API_KEY: str = os.getenv("CLOB_API_KEY", "")
    CLOB_API_SECRET: str = os.getenv("CLOB_API_SECRET", "")
    CLOB_API_PASSPHRASE: str = os.getenv("CLOB_API_PASSPHRASE", "")


    # API Endpoints
    GAMMA_API_URL: str = "https://gamma-api.polymarket.com"
    CLOB_API_URL: str = "https://clob.polymarket.com"
    WS_URL: str = "wss://ws-subscriptions-clob.polymarket.com/ws/market"

    # Network / Proxy
    HTTP_PROXY: str = os.getenv("HTTP_PROXY", "")
    HTTPS_PROXY: str = os.getenv("HTTPS_PROXY", "")

    class Config:
        env_file = ".env"
        case_sensitive = True
        extra = "ignore"

# Global settings instance
settings = Settings()
