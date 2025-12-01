# Flow Manager Django Microservice

A simple Django-based microservice that executes a configurable flow of tasks
sequentially. Each task's result is evaluated using conditions to determine
whether to proceed or end the flow.

## Tech Stack

- Python 3.12.12
- Django
- python-dotenv

## Project Setup


git clone https://github.com/<your-username>/flow-manager-django.git
cd flow-manager-django
python3 -m venv .venv
source .venv/bin/activate  # On Windows use .venv\Scripts\activate
pip install -r requirements.txt


## Create a .env file:


SECRET_KEY= * (Ask from the Owner for it) *
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1


## Run migrations & server:


python manage.py migrate
python manage.py runserver


## API
POST /api/execute-flow/
## Request body
{
  "flow": {
    "id": "flow123",
    "name": "Data processing flow",
    "start_task": "task1",
    "tasks": [
      { "name": "task1", "description": "Fetch data" },
      { "name": "task2", "description": "Process data" },
      { "name": "task3", "description": "Store data" }
    ],
    "conditions": [
      {
        "name": "condition_task1_result",
        "description": "Evaluate the result of task1. If successful, proceed to task2; otherwise, end the flow.",
        "source_task": "task1",
        "outcome": "success",
        "target_task_success": "task2",
        "target_task_failure": "end"
      },
      {
        "name": "condition_task2_result",
        "description": "Evaluate the result of task2. If successful, proceed to task3; otherwise, end the flow.",
        "source_task": "task2",
        "outcome": "success",
        "target_task_success": "task3",
        "target_task_failure": "end"
      }
    ]
  }
}
## Response
    * flow_id, flow_name
    * status: "success" or "failure"
    * context: shared data produced by tasks
    * execution_log: list of task results