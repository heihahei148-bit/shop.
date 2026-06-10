"""
数据库配置模块

配置SQLAlchemy异步数据库连接，提供数据库会话管理。
"""
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine
from sqlalchemy.orm import DeclarativeBase

from app.config.settings import settings

# 构建数据库连接URL
# 使用aiomysql驱动连接MySQL数据库，支持UTF-8编码
DATABASE_URL = (
    f"mysql+aiomysql://{settings.db_user}:{settings.db_password}"
    f"@{settings.db_host}:{settings.db_port}/{settings.db_name}?charset=utf8mb4"
)

# 创建异步数据库引擎
# DB_ECHO=true 时输出 SQL 日志，默认关闭，避免本地演示时日志过多。
engine = create_async_engine(
    DATABASE_URL,
    echo=settings.db_echo,
)

# 创建异步会话工厂
# autoflush=False: 禁用自动刷新
# autocommit=False: 禁用自动提交
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    autoflush=False,
    autocommit=False,
)

# SQLAlchemy基础模型类
# 所有数据库模型都应继承此类
class Base(DeclarativeBase):
    pass

# 数据库会话依赖注入函数
# 供FastAPI路由函数使用，自动管理会话生命周期
async def get_db():
    async with AsyncSessionLocal() as session:
        yield session
