"""
项目配置管理模块

使用Pydantic Settings管理应用配置，自动从.env文件加载配置项。
支持数据库、JWT、Redis、OSS等多种配置。
"""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """
    应用配置类
    
    所有配置项通过.env文件注入，支持类型自动转换和默认值。
    """
    # 数据库配置
    db_host: str
    db_port: int
    db_user: str
    db_password: str
    db_name: str
    db_echo: bool = False
    # JWT配置
    jwt_secret_key: str
    jwt_algorithm: str
    jwt_expire_minutes: int
    # Redis配置
    redis_host: str = "127.0.0.1"
    redis_port: int = 6379
    redis_password: str | None = None
    redis_db: int = 0
    redis_enabled: bool = True
    login_limit_times: int = 5
    login_limit_seconds: int = 60
    # OSS配置
    oss_enabled: bool = False
    oss_endpoint: str = ""
    oss_bucket_name: str = ""
    oss_access_key_id: str = ""
    oss_access_key_secret: str = ""
    oss_public_base_url: str = ""
    app_base_url: str = "http://127.0.0.1:8000"
    local_upload_dir: str = "static/uploads"
    # 订单定时任务
    order_close_minutes: int = 30
    scheduler_enabled: bool = True
    # CORS配置
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    @property
    def redis_url(self) -> str:
        auth = f":{self.redis_password}@" if self.redis_password else ""
        return f"redis://{auth}{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @property
    def cors_origin_list(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins.split(",") if origin.strip()]


settings = Settings()
