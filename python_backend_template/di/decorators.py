"""
Dependency Injection decorators
"""

from typing import Any, Optional, Union, Type, TypeAlias
from dependency_injector.providers import (
    Provider,
    Singleton,
    Factory,
    Object,
    List,
    Dict,
)

ProviderClass: TypeAlias = Type[Provider[Any]]

PROVIDER_TYPE_ATTR = "__provider_type__"
COMPONENT_NAME_ATTR = "__component_name__"
GROUP_NAME_ATTR = "__group_name__"
GROUP_ELEMENT_PROVIDER_ATTR = "__group_element_provider__"


def component(
    name: Optional[str] = None,
    provider_type: ProviderClass = Singleton,
):
    """
    Registers a class as a component.
    For now only supports singletons and factories
    """

    def wrapper(cls):
        setattr(cls, PROVIDER_TYPE_ATTR, provider_type)
        setattr(
            cls, COMPONENT_NAME_ATTR, name or _camel_case_to_snake_case(cls.__name__)
        )
        return cls

    return wrapper


def singleton(name: Optional[str] = None):
    """
    Registers a class as a singleton component
    """

    def wrapper(cls):
        return component(name, Singleton)(cls)

    return wrapper


def factory(name: Optional[str] = None):
    """
    Registers a class as a factory component
    """
    return component(name, Factory)


def value(name: Optional[str] = None):
    """
    Registers a value in the container
    """

    def wrapper(obj):
        return component(name, Object)(obj)

    return wrapper


def group(
    name: str,
    group_type: Union[List, Dict] = List,
    component_name: Optional[str] = None,
    component_provider: ProviderClass = Object,
):
    """
    Registers a component as part of a group. This is useful for registering multiple components under the same name.
    """

    def wrapper(obj):
        setattr(obj, PROVIDER_TYPE_ATTR, group_type)
        setattr(
            obj,
            COMPONENT_NAME_ATTR,
            component_name or _camel_case_to_snake_case(obj.__name__),
        )
        setattr(obj, GROUP_ELEMENT_PROVIDER_ATTR, component_provider)
        setattr(obj, GROUP_NAME_ATTR, name)
        return obj

    return wrapper


def _camel_case_to_snake_case(name: str) -> str:
    """
    Converts a CamelCase string to snake_case.
    """
    import re

    s1 = re.sub("(.)([A-Z][a-z]+)", r"\1_\2", name)
    return re.sub("([a-z0-9])([A-Z])", r"\1_\2", s1).lower()
