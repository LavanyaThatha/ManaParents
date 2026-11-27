import os # app/config.py

class Settings:

    SECRET_KEY = (
        "my-super-secret-key"
    )

    DATABASE_URL = (
        "sqlite:///./mana_parents.db"
    )

    ADMIN_EMAIL = (
        "admin@manaparents.com"
    )

    ADMIN_PASSWORD = (
        "admin123"
    )

    REQUEST_PAGE_SIZE = 10

settings = Settings()



'''
#Future Ready Version after deploying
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

settings = Settings()
'''