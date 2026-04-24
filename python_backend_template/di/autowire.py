import os
import sys
import inspect
import logging
from typing import Set, Optional, Type, Any, TypeVar
from dependency_injector.providers import (
    Provider,
    List as ListProvider,
    Dict as DictProvider,
)
from dependency_injector.containers import Container, DynamicContainer
from python_backend_template.di.decorators import (
    GROUP_ELEMENT_PROVIDER_ATTR,
    GROUP_NAME_ATTR,
    PROVIDER_TYPE_ATTR,
    COMPONENT_NAME_ATTR,
)

AUTOWIRED_CONTAINER_KEY = "aw"

logger = logging.getLogger(__name__)

T = TypeVar("T")


class Autowire:
    """
    Autowire class, sets up automatic dependency injection wiring
    """

    container: Container
    scan_modules: Optional[Set[str]]
    wiring_modules: Optional[Set[str]]
    autowired_container_key: str

    def __init__(
        self,
        container: Container,
        scan_modules: Optional[Set[str]] = None,
        wiring_modules: Optional[Set[str]] = None,
        autowired_container_key: str = AUTOWIRED_CONTAINER_KEY,
    ) -> None:
        if not isinstance(container, Container):
            raise ValueError(
                "Container must be an instance of dependency_injector.containers.Container"
            )

        self.container = container
        self.scan_modules = scan_modules or set()
        self.wiring_modules = wiring_modules or set()
        self.autowired_container_key = autowired_container_key

    def boot(self) -> Container:
        """
        Sets up automatic dependency injection and wiring
        """
        if self.scan_modules:
            logger.info("Scanning modules for components: %s", self.scan_modules)
            self._component_scan(self.scan_modules)

        if self.wiring_modules:
            logger.info(
                "Setting up container wiring for modules: %s", self.wiring_modules
            )
            self._setup_container_wiring(self.wiring_modules)

        return self.container

    def _component_scan(self, packages: Set[str]):
        """
        This method will scan the module AUTOWIRED_PKG recursively and inject all
        its components (classes using decorators like @component, @singleton or @factory)
        automatically
        """

        # Initialize components container
        if not hasattr(self.container, self.autowired_container_key):
            setattr(self.container, self.autowired_container_key, DynamicContainer())

        container: DynamicContainer = getattr(
            self.container, self.autowired_container_key
        )

        for pkg in packages:
            logger.info("Scanning package: %s", pkg)
            members = self._scan_members(pkg)
            for member_name, member in members:
                component_name = (
                    getattr(member, COMPONENT_NAME_ATTR)
                    if hasattr(member, COMPONENT_NAME_ATTR)
                    else None
                )
                if container.providers.get(component_name) is not None:
                    logger.debug(
                        "Component '%s' already exists in the container. Skipping registration of '%s'.",
                        component_name,
                        member,
                    )
                    continue

                if self._is_valid_component(member):
                    logger.info(
                        "Registering component: %s as %s", member, component_name
                    )
                    provider_cls: Type[Provider[T]] = getattr(
                        member, PROVIDER_TYPE_ATTR
                    )

                    if provider_cls is ListProvider:
                        group_name = getattr(member, GROUP_NAME_ATTR)
                        list_provider: ListProvider = getattr(
                            container, group_name, None
                        )
                        if list_provider is None:
                            setattr(
                                container,
                                group_name,
                                provider_cls(),
                            )
                            list_provider: ListProvider = getattr(
                                container, group_name, None
                            )

                        member_provider_cls: Type[Provider[T]] = getattr(
                            member, GROUP_ELEMENT_PROVIDER_ATTR
                        )

                        if component_name in map(
                            lambda x: getattr(x.provides, COMPONENT_NAME_ATTR),
                            list_provider.args,
                        ):
                            logger.debug(
                                "Component '%s' already exists in the list provider '%s'. Skipping registration of '%s'.",
                                component_name,
                                group_name,
                                member,
                            )
                            continue

                        list_provider.add_args(member_provider_cls(member))
                    elif provider_cls is DictProvider:
                        group_name = getattr(member, GROUP_NAME_ATTR)
                        dict_provider: DictProvider = getattr(
                            container, group_name, None
                        )
                        if dict_provider is None:
                            setattr(
                                container,
                                group_name,
                                provider_cls(),
                            )
                            dict_provider: DictProvider = getattr(
                                container, group_name, None
                            )

                        member_provider_cls: Type[Provider[T]] = getattr(
                            member, GROUP_ELEMENT_PROVIDER_ATTR
                        )

                        if component_name in dict_provider.kwargs.keys():
                            logger.debug(
                                "Component '%s' already exists in the dict provider '%s'. Skipping registration of '%s'.",
                                component_name,
                                group_name,
                                member,
                            )
                            continue

                        dict_provider.add_kwargs(
                            {component_name: member_provider_cls(member)}
                        )
                    else:
                        setattr(
                            container,
                            component_name,
                            provider_cls(member),
                        )
                elif member.__name__.startswith(pkg):
                    logger.info("Recursively scanning subpackage: %s", member.__name__)
                    self._component_scan([f"{pkg}.{member_name}"])

    def _setup_container_wiring(self, wiring_modules: Set[str]):
        """
        Enables module subjects (classes, functions) to inject di components
        """
        container = self.container
        modules = []

        for module_name in wiring_modules:
            modules = self._scan_wiring_modules(sys.modules[module_name], modules)

        container.wire(modules=modules)

    def _scan_members(self, pkg: str) -> list:
        """
        Scans member within the package folder
        """
        __import__(pkg)

        module = sys.modules[pkg]
        if (
            module.__file__ is not None
            and os.path.basename(module.__file__) == "__init__.py"
        ):
            module_dir = os.path.dirname(module.__file__)
            for file in os.listdir(module_dir):
                path = os.path.join(module_dir, file)
                if (os.path.isdir(path) or file.endswith(".py")) and file not in [
                    "__init__.py",
                    "__pycache__",
                ]:
                    mod = os.path.splitext(file)[0]
                    __import__(f"{pkg}.{mod}")

        members = inspect.getmembers(
            module,
            lambda m: (self._is_valid_component(m)) or inspect.ismodule(m),
        )

        return members

    def _is_valid_component(self, member: Any) -> bool:
        """
        Checks if the member is a valid component (has the required attributes)
        """
        return (
            (inspect.isclass(member) or inspect.isfunction(member))
            and hasattr(member, PROVIDER_TYPE_ATTR)
            and hasattr(member, COMPONENT_NAME_ATTR)
        )

    def _scan_wiring_modules(self, module, modules: list = []) -> list:
        """
        Deep scans components for wiring
        """
        modules.append(module)
        child_modules = inspect.getmembers(
            module,
            lambda m: inspect.ismodule(m) and m.__name__.startswith(module.__name__),
        )

        for _, child_module in child_modules:
            self._scan_wiring_modules(child_module, modules)

        return modules
