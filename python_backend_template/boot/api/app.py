from python_backend_template.common import Container, create_app as common_create_app


COMPONENTS_PACKAGE = "python_backend_template.components"
ROUTES_PACKAGE = "python_backend_template.boot.api.routes"


def create_app() -> Container:
    """
    Create and configure the application container, and manage its resources.
    """
    return common_create_app(
        wiring_modules={COMPONENTS_PACKAGE, ROUTES_PACKAGE},
    )
