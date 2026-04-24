from dependency_injector.providers import Dict, Factory, List, Object, Singleton

from python_backend_template.di.decorators import (
    COMPONENT_NAME_ATTR,
    GROUP_ELEMENT_PROVIDER_ATTR,
    GROUP_NAME_ATTR,
    PROVIDER_TYPE_ATTR,
    _camel_case_to_snake_case,
    component,
    factory,
    group,
    singleton,
)


def test_component_uses_snake_case_name_by_default() -> None:
    @component()
    class SampleService:
        pass

    assert getattr(SampleService, PROVIDER_TYPE_ATTR) is Singleton
    assert getattr(SampleService, COMPONENT_NAME_ATTR) == "sample_service"


def test_singleton_and_factory_set_expected_provider_types() -> None:
    @singleton()
    class SingletonService:
        pass

    @factory()
    class FactoryService:
        pass

    assert getattr(SingletonService, PROVIDER_TYPE_ATTR) is Singleton
    assert getattr(FactoryService, PROVIDER_TYPE_ATTR) is Factory


def test_group_registers_group_metadata() -> None:
    @group(
        name="handlers",
        group_type=Dict,
        component_name="user_created",
        component_provider=Factory,
    )
    class UserCreatedHandler:
        pass

    assert getattr(UserCreatedHandler, PROVIDER_TYPE_ATTR) is Dict
    assert getattr(UserCreatedHandler, COMPONENT_NAME_ATTR) == "user_created"
    assert getattr(UserCreatedHandler, GROUP_NAME_ATTR) == "handlers"
    assert getattr(UserCreatedHandler, GROUP_ELEMENT_PROVIDER_ATTR) is Factory


def test_group_defaults_to_list_provider_and_snake_case_name() -> None:
    @group(name="hooks")
    class BeforeSaveHook:
        pass

    assert getattr(BeforeSaveHook, PROVIDER_TYPE_ATTR) is List
    assert getattr(BeforeSaveHook, COMPONENT_NAME_ATTR) == "before_save_hook"
    assert getattr(BeforeSaveHook, GROUP_NAME_ATTR) == "hooks"
    assert getattr(BeforeSaveHook, GROUP_ELEMENT_PROVIDER_ATTR) is Object


def test_camel_case_to_snake_case_handles_acronyms() -> None:
    assert _camel_case_to_snake_case("HTTPRequestParser") == "http_request_parser"
