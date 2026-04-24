from python_backend_template.common import Container, create_app as common_create_app

COMPONENTS_PACKAGES = [
    "python_backend_template.components",
    "python_backend_template.boot.workflows.flows",
    "python_backend_template.boot.workflows.activities",
]
WORKFLOWS_PACKAGE = "python_backend_template.boot.workflows"


def create_app() -> Container:
    """Build and configure the application."""
    return common_create_app(
        scan_modules=set(COMPONENTS_PACKAGES),
        wiring_modules={WORKFLOWS_PACKAGE},
    )
