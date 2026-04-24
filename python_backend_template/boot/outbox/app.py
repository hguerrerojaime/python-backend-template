from python_backend_template.common.app import create_app as common_create_app
from python_backend_template.common.container import Container


def create_app() -> Container:
    """Create and configure the application."""
    return common_create_app(
        scan_modules={"python_backend_template.components", "python_backend_template.boot.outbox"},
        wiring_modules={"python_backend_template.components", "python_backend_template.boot.outbox"},
    )
