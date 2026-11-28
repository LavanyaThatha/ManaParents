# app/config.py

import os

class Settings:

    SECRET_KEY = os.getenv(
        "SECRET_KEY",
        "my-super-secret-key"
    )

    DATABASE_URL = os.getenv(
        "DATABASE_URL",
        "sqlite:///./mana_parents.db"
    )

    ADMIN_EMAIL = os.getenv(
        "ADMIN_EMAIL",
        "admin@manaparents.com"
    )

    ADMIN_PASSWORD = os.getenv(
        "ADMIN_PASSWORD",
        "admin123"
    )

settings = Settings()