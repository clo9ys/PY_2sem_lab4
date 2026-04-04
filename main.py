from src import FileTaskSource, GenerationTaskSource, ApiTaskSource
from src.models import ValidationError, Task, TaskStatus
from src.logger import make_logger
from src.task_queue import TaskQueue

logger = make_logger()

def print_menu():
    print("\n--- МЕНЮ УПРАВЛЕНИЯ ЗАДАЧАМИ ---")
    print("1. Показать все")
    print("2. Фильтр по приоритету")
    print("3. Фильтр по статусу")
    print("4. Найти по ID")
    print("5. Сменить статус задачи")
    print("6. Добавить задачу")
    print("7. Удалить задачу")
    print("8. Статистика")
    print("0. Выход")
    print("-" * 32)

def load_data() -> TaskQueue:
    queue = TaskQueue()
    task_sources = [
        FileTaskSource("tasks.json"),
        GenerationTaskSource(5),
        ApiTaskSource(),
    ]
    for source in task_sources:
        try:
            tasks = source.get_tasks()
            for task in tasks:
                try:
                    queue.add(task)
                except ValidationError as e:
                    logger.error(f"Пропущена задача: {e}")
        except Exception as e:
            logger.error(f"Ошибка загрузки задачи: {e}")
    return queue

def add_task(queue: TaskQueue):
    try:
        new_id = input(f"Введите ID: ").strip()
        title = input(f"Введите название задачи (не короче 4 символов): ").strip()
        priority = int(input(f"Введите приоритет от 1 до 10 (1-высший, 10-низший): ").strip())

        new_task = Task(id=new_id, title=title, priority=priority)

        queue.add(new_task)

        print(f"Задача {title} успешно добавлена в очередь")
        logger.info(f"Вручную добавлена задача ID: {new_id}")

    except ValueError:
        print(f"Ошибка: приоритет должен быть целым числом")
    except ValidationError as e:
        print(f"Ошибка валидации: {e}")

def filter_by_status(queue: TaskQueue):
    statuses = list(TaskStatus)

    for k, v in enumerate(statuses, 1):
        print(f"{k}. {v.value}")

    try:
        choice = int(input("Выберите номер статуса: "))
        if 1 <= choice <= len(statuses):
            status = statuses[choice - 1]
            found = False
            for task in queue.status_filter(status):
                if not found:
                    print(f"Задачи со статусом {status.value}:")
                    found = True
                print(task)
            if not found:
                print("Задач с таким статусом пока нет")
        else:
            print("Неверный номер")

    except ValueError:
        print("Ошибка: введите целое число")


def change_status(queue: TaskQueue):
    task_id = input("Введите ID задачи для смены статуса: ").strip()
    task = queue.get_task(task_id)

    if not task:
        print(f"Ошибка: Задача с ID {task_id} не найдена")
        return

    print(f"Текущий статус: {task.status.value}")
    statuses = list(TaskStatus)
    for k, v in enumerate(statuses, 1):
        print(f"{k}. {v.value}")

    try:
        choice = int(input("Выберите новый статус: "))
        if 1 <= choice <= len(statuses):
            new_status = statuses[choice - 1]
            task.set_status(new_status)
            print(f"Статус задачи {task_id} успешно изменен на {new_status.value}")
        else:
            print("Неверный выбор")
    except (ValueError, ValidationError) as e:
        print(f"Ошибка: {e}")


def main():
    queue = load_data()
    print(f"Загружено задач: {len(queue)}")

    while True:
        print_menu()
        choice = input(f">>>>>> ").strip()

        match choice:
            case "1":
                print("Список задач:")
                for task in queue:
                    print(task)

            case "2":
                try:
                    prio = int(input("Введите минимальный приоритет: "))
                    print(f"Задачи с приоритетом <= {prio}:")

                    for task in queue.priority_filter(prio):
                        print(f"{task}")

                except ValueError:
                    print("Ошибка: приоритет должен быть целым числом от 1 до 10")

            case "3":
                filter_by_status(queue)

            case "4":
                id1 = input("Введите ID задачи: ")
                task = queue.get_task(id1)

                if task:
                    print(task)
                else:
                    print(f"Задача не найдена")

            case "5":
                change_status(queue)

            case "6":
                add_task(queue)

            case "7":
                task_id = input("Введите ID задачи для удаления: ").strip()
                if queue.remove(task_id):
                    print(f"Задача {task_id} удалена")
                else:
                    print(f"Ошибка: задача с ID {task_id} не существует")

            case "8":
                total_priority = sum(task.priority for task in queue)
                average_priority = total_priority / len(queue) if len(queue) != 0 else 0
                print(f"Количество задач: {len(queue)}")
                print(f"Средний приоритет задач: {average_priority}")

            case "0":
                print("Выход")
                break

            case _:
                print("Неверный выбор")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("Завершение работы")
    except Exception as e:
        logger.critical(f"Критическая ошибка: {e}")
        print(f"Произошла критическая ошибка: {e}")