import asyncio
from src.task_queue import TaskQueue
from src.protocol import TaskHandler
from src.logger import make_logger
from src.models import ValidationError

logger = make_logger()


class AsyncExecutor:
    def __init__(self, queue: TaskQueue, handlers: dict[str, TaskHandler]):
        self.queue = queue
        self.handlers = handlers
        self._is_running = False

    async def __aenter__(self):
        self._is_running = True
        logger.info("--- Асинхронный исполнитель запущен ---")
        return self

    async def __aexit__(self, exc_type, exc_val, exc_tb):
        self._is_running = False
        await self.queue.stop()
        if exc_type:
            logger.critical(f"Executor упал с критической ошибкой: {exc_val}")
        logger.info("--- Асинхронный исполнитель остановлен ---")

    async def run(self):
        """Основной цикл обработки задач"""
        try:
            async for task in self.queue:
                task_id = getattr(task, 'id', 'unknown')
                task_type = getattr(task, 'task_type', 'default')

                handler = self.handlers.get(task_type)
                if not handler:
                    logger.error(f"Задача {task_id}: Обработчик для типа '{task_type}' не найден.")
                    continue

                try:
                    logger.info(f"Задача {task_id} ({task_type}) через {handler.__class__.__name__}")
                    await handler.handle(task)
                    logger.info(f"Задача {task_id} выполнена успешно.")

                except ValidationError as e:
                    logger.warning(f"Задача {task_id}: Ошибка валидации: {e}")

                except asyncio.CancelledError:
                    logger.info(f"Обработка задачи {task_id} была прервана.")
                    raise

                except Exception as e:
                    logger.error(f"Задача {task_id} вызвала системный сбой: {e}")
                    print(f"Критический сбой при обработке {task_id}")

        except asyncio.CancelledError:
            logger.info("Цикл обработки задач остановлен.")
        except Exception as e:
            logger.critical(f"Фатальная ошибка: {e}")