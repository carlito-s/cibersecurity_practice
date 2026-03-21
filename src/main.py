from fastapi import FastAPI
from src.db.database import inicializar_db
from src.routes import libros, auth

app = FastAPI(title="Biblioteca API", version="1.0.0")

app.include_router(auth.router)
app.include_router(libros.router)


@app.on_event("startup")
def startup():
    inicializar_db()


@app.get("/")
def root():
    return {"mensaje": "Biblioteca API corriendo"}