from src.models import Task, TaskStatus, ValidationError
from typing import Iterable, Iterator
from src.logger import make_logger

logger = make_logger()

class TaskQueue:
    def __init__(self, tasks: Iterable[Task] | None = None):
        self._tasks: list[Task] = list(tasks) if tasks else []

    def add(self, task: Task) -> None:
        if any(t.id == task.id for t in self):
            logger.error(f"Попытка добавить существующую задачу")
            raise ValidationError(f"Задача с ID {task.id} уже существует")
        self._tasks.append(task)
        logger.info(f"Задача {task.id} успешно добавлена")

    def remove(self, task_id: str) -> bool:
        task = self.get_task(task_id)
        if task:
            self._tasks.remove(task)
            logger.info(f"Задача {task_id} удалена")
            return True

        logger.warning(f"Попытка удалить несуществующую задачу")
        return False

    def __iter__(self) -> Iterator[Task]:
        for task in self._tasks:
            yield task

    def status_filter(self, status: TaskStatus) -> Iterator[Task]:
        for task in self:
            if task.status == status:
                yield task

    def priority_filter(self, min_priority: int) -> Iterator[Task]:
        for task in self:
            if task.priority <= min_priority:
                yield task

    def get_task(self, task_id: str) -> Task | None:
        return next((task for task in self if str(task.id) == task_id), None) # None при выбрасывании StopIteration

    def __len__(self):
        return len(self._tasks)