from typing import Dict, List, Any, Optional

from .tasks import TASK_REGISTRY, BaseTask, TaskResult


class FlowManager:
    """
    Generic flow manager that executes tasks based on a JSON definition.
    """

    def __init__(self, flow_definition: Dict[str, Any], task_registry=None):
        self.flow_definition = flow_definition
        self.task_registry = task_registry or TASK_REGISTRY
        self.context: Dict[str, Any] = {}
        self.execution_log: List[Dict[str, Any]] = []

    def _get_task(self, task_name: str) -> Optional[BaseTask]:
        return self.task_registry.get(task_name)

    def _find_condition_for_task(self, source_task_name: str) -> Optional[Dict[str, Any]]:
        conditions = self.flow_definition.get("conditions", [])
        for cond in conditions:
            if cond.get("source_task") == source_task_name:
                return cond
        return None

    def run(self) -> Dict[str, Any]:
        flow_id = self.flow_definition.get("id")
        flow_name = self.flow_definition.get("name")
        current_task_name = self.flow_definition.get("start_task")

        if not current_task_name:
            return {
                "flow_id": flow_id,
                "flow_name": flow_name,
                "status": "failure",
                "reason": "No start_task defined",
            }

        while current_task_name and current_task_name != "end":
            task = self._get_task(current_task_name)
            if not task:
                self.execution_log.append(
                    {
                        "task": current_task_name,
                        "status": "failure",
                        "message": f"Task '{current_task_name}' not found in registry",
                    }
                )
                return {
                    "flow_id": flow_id,
                    "flow_name": flow_name,
                    "status": "failure",
                    "execution_log": self.execution_log,
                }

            # Run the task
            result: TaskResult = task.run(self.context)
            result_dict = result.to_dict()
            self.execution_log.append(result_dict)

            # Find condition for this task
            condition = self._find_condition_for_task(task.name)

            if not condition:
                # If no condition is defined, we end the flow
                break

            expected_outcome = condition.get("outcome")
            if result.status == expected_outcome:
                next_task_name = condition.get("target_task_success")
            else:
                next_task_name = condition.get("target_task_failure")

            if not next_task_name or next_task_name == "end":
                current_task_name = "end"
            else:
                current_task_name = next_task_name

        overall_status = (
            "success"
            if self.execution_log and self.execution_log[-1].get("status") == "success"
            else "failure"
        )

        return {
            "flow_id": flow_id,
            "flow_name": flow_name,
            "status": overall_status,
            "context": self.context,
            "execution_log": self.execution_log,
        }
