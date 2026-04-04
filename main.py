from src.logger import make_logger
from src.cli import load_data, print_menu, filter_by_status, change_status, add_task

logger = make_logger()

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