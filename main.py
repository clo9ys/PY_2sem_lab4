import asyncio
from src.logger import make_logger
from src.cli import load_data, print_menu, filter_by_status, change_status, add_task
from src.executor import AsyncExecutor
from src.handlers import LogTaskHandler, HeavyComputationHandler

logger = make_logger()


async def main():
    queue = load_data()
    print(f"Загружено задач из источников: {len(queue)}")

    handlers = {
        "default": LogTaskHandler(),
        "heavy": HeavyComputationHandler(),
    }

    async with AsyncExecutor(queue, handlers) as executor:
        worker_task = asyncio.create_task(executor.run())

        print("\n--- Асинхронный исполнитель запущен в фоновом режиме ---")

        while True:
            print_menu()

            choice = await asyncio.to_thread(input, ">>>>>> ")
            choice = choice.strip()

            match choice:
                case "1":
                    print("\nСписок задач (текущее состояние очереди):")
                    for task in queue:
                        print(task)

                case "2":
                    try:
                        p_str = await asyncio.to_thread(input, "Введите макс. приоритет (1-10): ")
                        prio = int(p_str.strip())
                        print(f"\nЗадачи с приоритетом <= {prio}:")
                        for task in queue.priority_filter(prio):
                            print(task)
                    except ValueError:
                        print("Ошибка: введите целое число")

                case "3":
                    filter_by_status(queue)

                case "4":
                    id1 = await asyncio.to_thread(input, "Введите ID задачи: ")
                    task = queue.get_task(id1.strip())
                    print(task if task else "Задача не найдена")

                case "5":
                    change_status(queue)

                case "6":
                    add_task(queue)

                case "7":
                    tid_raw = await asyncio.to_thread(input, "Введите ID для удаления: ")
                    task_id = tid_raw.strip()
                    if queue.remove(task_id):
                        print(f"Задача {task_id} удалена.")
                    else:
                        print(f"Ошибка: задача с ID {task_id} не существует")

                case "8":
                    if len(queue) != 0:
                        total_priority = sum(task.priority for task in queue)
                        average_priority = total_priority / len(queue)
                        print(f"Количество задач: {len(queue)}")
                        print(f"Средний приоритет задач: {average_priority:.2f}")
                    else:
                        print("Очередь пуста.")

                case "0":
                    print("Выход из системы...")
                    break

                case _:
                    print("Неверный выбор")

        worker_task.cancel()
        try:
            await worker_task
        except asyncio.CancelledError:
            logger.info("Воркер успешно остановлен.")


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("\nПрограмма принудительно завершена")
    except Exception as e:
        logger.critical(f"Критическая ошибка: {e}", exc_info=True)
        print(f"Произошла критическая ошибка: {e}")