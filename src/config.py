import os

SECRET_KEY = os.environ.get("SECRET_KEY", "clave_secreta_123")

DEBUG = os.environ.get("DEBUG", "True") == "True"

DATABASE_PATH = "biblioteca.db"

TOKEN_EXPIRE_HOURS = 8
ALGORITHM = "HS256"