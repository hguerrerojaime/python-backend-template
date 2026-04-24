from dependency_injector.providers import Configuration

from python_backend_template.di.configure import REQUIRED, configure, defaults


def test_defaults_excludes_required_values() -> None:
    assert defaults({"host": "0.0.0.0", "port": REQUIRED, "debug": False}) == {
        "host": "0.0.0.0",
        "debug": False,
    }


def test_configure_loads_required_and_optional_values_from_env(monkeypatch) -> None:
    monkeypatch.setenv("HOST", "127.0.0.1")
    monkeypatch.setenv("PORT", "8080")
    config = Configuration(strict=True)

    configure(
        config,
        {
            "host": "0.0.0.0",
            "port": REQUIRED,
        },
    )

    assert config.host() == "127.0.0.1"
    assert config.port() == "8080"


def test_configure_falls_back_to_default_for_optional_values(monkeypatch) -> None:
    monkeypatch.delenv("LOG__LEVEL", raising=False)
    config = Configuration(strict=True)

    configure(config, {"log__level": "INFO"})

    assert config.log__level() == "INFO"
