import os


def _get_env(name, default):
    value = os.getenv(name)
    if value is None or value == "":
        return default
    return value


class Config:
    SQLALCHEMY_DATABASE_URI = _get_env(
        "DATABASE_URL",
        "postgresql://user:password@db:5432/mydb",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    CORS_ORIGINS = _get_env("CORS_ORIGINS", "http://localhost:4200")
