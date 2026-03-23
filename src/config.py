import os
import sys
from dotenv import load_dotenv

load_dotenv()  # carga el .env en os.environ antes de leer las variables

SECRET_KEY = os.environ.get("SECRET_KEY")
if not SECRET_KEY:
    sys.exit("ERROR: La variable de entorno SECRET_KEY no está definida. La app no puede arrancar.")

DEBUG = os.environ.get("DEBUG", "False") == "True"

DATABASE_PATH = "biblioteca.db"
TOKEN_EXPIRE_HOURS = 8
ALGORITHM = "HS256"