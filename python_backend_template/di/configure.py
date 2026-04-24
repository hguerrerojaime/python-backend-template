from dependency_injector.providers import Configuration


REQUIRED = "REQUIRED"


def configure(config: Configuration, settings: dict = {}):
    """
    Setups the application configuration
    """
    for key in settings:
        default = settings.get(key)
        required = default == REQUIRED
        if required:
            config.__getattr__(key).from_env(key.upper(), required=required)
        else:
            config.__getattr__(key).from_env(key.upper(), default=default)


def defaults(settings: dict = {}):
    defaults = {}
    for k, v in settings.items():
        if v != REQUIRED:
            defaults[k] = v
    return defaults
