
"""
Shop项目主应用入口文件

本文件定义了FastAPI应用实例，配置了CORS中间件、全局异常处理、
路由注册以及应用启动/关闭时的钩子函数。
"""
from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from sqlalchemy import text

# 导入配置和工具模块
from app.config.database import AsyncSessionLocal
from app.config.redis import redis_client
from app.config.redis import close_redis
from app.config.settings import settings
from app.router import cart, category, order, product, upload, user
from app.tasks.scheduler import shutdown_scheduler, start_scheduler
from app.utils.exceptions import AppException
from app.utils.response import fail


# 创建FastAPI应用实例
app = FastAPI(
    title="Shop商城系统API",
    description="商城系统后端API接口文档",
    version="1.0.0"
)

# 注册API路由（统一前缀/api/v1）
# 商品分类路由
app.include_router(category.router, prefix="/api/v1")
# 用户路由（注册、登录、权限验证）
app.include_router(user.router, prefix="/api/v1")
# 商品路由
app.include_router(product.router, prefix="/api/v1")
# 购物车路由
app.include_router(cart.router, prefix="/api/v1")
# 订单路由
app.include_router(order.router, prefix="/api/v1")
# 文件上传路由
app.include_router(upload.router, prefix="/api/v1")
app.mount("/static", StaticFiles(directory="static"), name="static")


# 配置CORS跨域中间件
# 允许前端通过浏览器访问后端API
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,  # 允许的前端地址列表
    allow_credentials=True,  # 允许携带Cookie和Token
    allow_methods=["*"],     # 允许所有HTTP方法
    allow_headers=["*"],     # 允许所有请求头
)


    
   
         
         


# 全局业务异常处理器
# 捕获AppException并统一返回格式
@app.exception_handler(AppException)
async def app_exception_handler(request: Request, exc: AppException):
    return JSONResponse(
        status_code=200,
        content=fail(message=exc.message, code=exc.code)
    )


# 全局参数校验异常处理器
# 捕获请求参数校验失败的异常
@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    return JSONResponse(
        status_code=200,
        content=fail(message="参数校验失败", code=422, data=exc.errors())
    )


# 健康检查接口
# 用于检查服务是否正常运行
@app.get("/ping")
async def ping():
    return {"message": "pong"}


@app.get("/health")
async def health():
    mysql_ok = False
    redis_ok = not settings.redis_enabled

    try:
        async with AsyncSessionLocal() as db:
            await db.execute(text("SELECT 1"))
            mysql_ok = True
    except Exception:
        mysql_ok = False

    if settings.redis_enabled and redis_client:
        try:
            redis_ok = bool(await redis_client.ping())
        except Exception:
            redis_ok = False

    return {
        "mysql": "ok" if mysql_ok else "error",
        "redis": "ok" if redis_ok else "disabled" if not settings.redis_enabled else "error",
        "oss": "enabled" if settings.oss_enabled else "local",
        "scheduler": "enabled" if settings.scheduler_enabled else "disabled",
    }


# 欢迎接口
@app.get("/hello")
async def hello():
    return {"message": "hello shop"}    


# 应用启动钩子
# 在应用启动时执行初始化任务
@app.on_event("startup")
async def on_startup():
    # 启动定时任务调度器
    start_scheduler()


# 应用关闭钩子
# 在应用关闭时执行清理任务
@app.on_event("shutdown")
async def on_shutdown():
    # 关闭定时任务调度器
    shutdown_scheduler()
    # 关闭Redis连接
    await close_redis()
