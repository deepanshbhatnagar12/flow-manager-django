from abc import ABC, abstractmethod


class TaskResult:
    def __init__(self, name: str, status: str, data=None, message: str = ""):
        self.name = name
        self.status = status  # "success" or "failure"
        self.data = data or {}
        self.message = message

    def to_dict(self):
        return {
            "task": self.name,
            "status": self.status,
            "data": self.data,
            "message": self.message,
        }


class BaseTask(ABC):
    """
    Abstract base task. All tasks should extend this class.
    """

    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def run(self, context: dict) -> TaskResult:
        """
        Execute the task.
        :param context: shared data across tasks
        :return: TaskResult
        """
        raise NotImplementedError


class FetchDataTask(BaseTask):
    def __init__(self):
        super().__init__(name="task1")

    def run(self, context: dict) -> TaskResult:
        # Example: pretend to fetch data from some external source
        # For the test, we just create dummy data.
        fetched_data = {"numbers": [1, 2, 3, 4, 5]}

        context["raw_data"] = fetched_data

        return TaskResult(
            name=self.name,
            status="success",
            data=fetched_data,
            message="Data fetched successfully",
        )


class ProcessDataTask(BaseTask):
    def __init__(self):
        super().__init__(name="task2")

    def run(self, context: dict) -> TaskResult:
        raw_data = context.get("raw_data")
        if not raw_data:
            return TaskResult(
                name=self.name,
                status="failure",
                message="No raw_data found in context",
            )

        numbers = raw_data.get("numbers", [])
        processed = {
            "count": len(numbers),
            "sum": sum(numbers),
            "average": sum(numbers) / len(numbers) if numbers else 0,
        }

        context["processed_data"] = processed

        return TaskResult(
            name=self.name,
            status="success",
            data=processed,
            message="Data processed successfully",
        )


class StoreDataTask(BaseTask):
    def __init__(self):
        super().__init__(name="task3")

    def run(self, context: dict) -> TaskResult:
        processed = context.get("processed_data")
        if not processed:
            return TaskResult(
                name=self.name,
                status="failure",
                message="No processed_data found in context",
            )

        # For this assignment, we won't actually persist to DB.
        # We'll just pretend to store and put it in context.
        context["stored"] = True

        return TaskResult(
            name=self.name,
            status="success",
            data={"stored": True, "stored_data": processed},
            message="Data stored successfully (simulated)",
        )


# Registry to map task names to implementations
TASK_REGISTRY = {
    "task1": FetchDataTask(),
    "task2": ProcessDataTask(),
    "task3": StoreDataTask(),
}
