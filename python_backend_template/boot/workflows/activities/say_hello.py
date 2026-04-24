from temporalio import activity
from python_backend_template.di import group


@group("temporal__activities")
@activity.defn
def build_greeting(name: str) -> str:
    return f"Hello, {name}!"


@group("temporal__activities")
@activity.defn
def build_time_of_day() -> str:
    return "Hope you're having a great day."


@group("temporal__activities")
@activity.defn
def build_signature() -> str:
    return "- from your Temporal worker"
