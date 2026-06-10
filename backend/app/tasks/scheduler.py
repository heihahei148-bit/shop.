from apscheduler.schedulers.asyncio import AsyncIOScheduler

from app.config.database import AsyncSessionLocal
from app.config.settings import settings
from app.service.order_service import close_timeout_orders


scheduler = AsyncIOScheduler(timezone="Asia/Shanghai")


async def close_timeout_orders_job():
    async with AsyncSessionLocal() as db:
        closed_count = await close_timeout_orders(db, settings.order_close_minutes)

        if closed_count:
            print(f"已自动关闭 {closed_count} 个超时未支付订单")


def start_scheduler():
    if not settings.scheduler_enabled or scheduler.running:
        return

    scheduler.add_job(
        close_timeout_orders_job,
        "interval",
        minutes=1,
        id="close_timeout_orders",
        replace_existing=True,
    )
    scheduler.start()


def shutdown_scheduler():
    if scheduler.running:
        scheduler.shutdown()
