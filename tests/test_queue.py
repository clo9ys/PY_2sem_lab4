import pytest
from src.models import Task, TaskStatus, ValidationError
from src.task_queue import TaskQueue

@pytest.fixture
def queue():
    q = TaskQueue()
    q.add(Task(id="67", title="First Task", priority=1, status=TaskStatus.NEW))
    q.add(Task(id="52", title="Second Task", priority=5, status=TaskStatus.IN_PROGRESS))
    q.add(Task(id="69", title="Third Task", priority=10, status=TaskStatus.DONE))
    return q

def test_queue_iteration(queue):
    tasks = [t for t in queue]
    assert len(tasks) == 3
    assert tasks[0].id == "67"

def test_queue_reusability(queue):
    # Проверка повторного обхода Iterable
    first_pass = list(queue)
    second_pass = list(queue)
    assert len(first_pass) == len(second_pass)
    assert first_pass[0].id == second_pass[0].id

def test_priority_filter(queue):
    filtered = queue.priority_filter(5)
    results = list(filtered)
    assert len(results) == 2
    assert all(t.priority <= 5 for t in results)

def test_status_filter(queue):
    filtered = queue.status_filter(TaskStatus.DONE)
    results = list(filtered)
    assert len(results) == 1
    assert results[0].id == "69"

def test_duplicate_id_error(queue):
    with pytest.raises(ValidationError, match="уже существует"):
        queue.add(Task(id="67", title="Duplicate", priority=1))

def test_get_task(queue):
    task = queue.get_task("52")
    assert task is not None
    assert task.title == "Second Task"

def test_get_task_not_found(queue):
    assert queue.get_task("666") is None

def test_remove_task(queue):
    assert len(queue) == 3
    assert queue.remove("52") is True
    assert len(queue) == 2
    assert queue.get_task("52") is None

def test_aggregation_compatibility(queue):
    total_priority = sum(t.priority for t in queue)
    assert total_priority == 16