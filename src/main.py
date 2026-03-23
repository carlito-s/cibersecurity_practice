from fastapi import FastAPI
from src.db.database import inicializar_db
from src.routes import auth
from src.routes.libros import router, router_admin

app = FastAPI(title="Biblioteca API", version="1.0.0")

app.include_router(auth.router)
app.include_router(router)
app.include_router(router_admin)


@app.on_event("startup")
def startup():
    inicializar_db()


@app.get("/")
def root():
    return {"mensaje": "Biblioteca API corriendo"}