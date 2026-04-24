"""
Contains the application configuration
"""

SETTINGS = {
    "host": "0.0.0.0",
    "port": "8080",
    "environment": "local",
    "log__level": "INFO",
    "temporal__target": "temporal:7233",
    "temporal__namespace": "default",
    "temporal__max_workers": "100",
    "database__dsn": "postgresql+asyncpg://app:app@db:5432/app",
    "database__echo": "false",
    "outbox__max_attempts": "25",
    "outbox__min_sleep": "1",
    "outbox__max_sleep": "30",
    "outbox__poll_limit": "100",
}
