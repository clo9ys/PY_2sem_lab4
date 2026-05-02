import asyncio
import random
from src.models import Task, ValidationError
from src.logger import make_logger

logger = make_logger()

class LogTaskHandler:
    async def handle(self, task: Task) -> None:
        logger.info(f"[LogHandler] Обработка задачи {task.id}: {task.title}")
        print(f"[LOG] Задача {task.id} обработана")

class HeavyComputationHandler:
    async def handle(self, task: Task) -> None:
        logger.info(f"[HeavyHandler] Старт тяжелой задачи {task.id}")
        wait_time = random.uniform(1, 3)

        await asyncio.sleep(wait_time)

        print(f"[HEAVY] Задача {task.id} завершена за {wait_time:.2f}c")

