import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    PROJECT_NAME: str = "Smart AI Traffic Management System"
    API_V1_STR: str = "/api/v1"
    SECRET_KEY: str = os.getenv("SECRET_KEY", "smart-traffic-super-secret-key-change-in-production")
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 # 24 hours

    # Database
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite+aiosqlite:///./smart_traffic.db")

    # Map settings
    GOOGLE_MAPS_API_KEY: str = os.getenv("GOOGLE_MAPS_API_KEY", "")
    DEFAULT_CITY_LAT: float = 40.7128
    DEFAULT_CITY_LNG: float = -74.0060

    # Simulation settings
    SIMULATION_VEHICLE_COUNT: int = 15
    SIMULATION_TICK_INTERVAL_MS: int = 1000
    EMERGENCY_REROUTE_THRESHOLD: float = 2.2 # Cost penalty delta threshold to justify rerouting

    class Config:
        case_sensitive = True

settings = Settings()
