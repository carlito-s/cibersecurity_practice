from fastapi import APIRouter, HTTPException, Depends, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
import jwt

from src.schemas.libro import LibroCreate, LibroResponse
from src.services import libro_service
from src.services.auth_service import verificar_token
from src.config import SECRET_KEY

router = APIRouter(prefix="/api/libros", tags=["libros"])
security = HTTPBearer()


def get_current_user(credentials: Annotated[HTTPAuthorizationCredentials, Depends(security)]):
    try:
        return verificar_token(credentials.credentials)
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token expirado")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Token inválido")


def require_admin(user: Annotated[dict, Depends(get_current_user)]):
    if user.get("rol") != "admin":
        raise HTTPException(status_code=403, detail="Se requiere rol admin")
    return user


# --- Endpoints públicos ---

@router.get("/", response_model=list[LibroResponse])
def listar_libros():
    return libro_service.obtener_todos()


@router.get("/{libro_id}", response_model=LibroResponse)
def obtener_libro(libro_id: int):
    libro = libro_service.obtener_por_id(libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro

@router.get("/buscar/autor")
def buscar_por_autor(autor: str):
    return libro_service.buscar_por_autor(autor)


# --- Endpoints protegidos ---

@router.post("/", response_model=LibroResponse, status_code=201)
def crear_libro(libro: LibroCreate, user: Annotated[dict, Depends(get_current_user)]):
    libro_id = libro_service.crear(libro.titulo, libro.autor, libro.anio)
    return libro_service.obtener_por_id(libro_id)


@router.delete("/{libro_id}", status_code=204)
def eliminar_libro(libro_id: int, user: Annotated[dict, Depends(require_admin)]):
    if not libro_service.eliminar(libro_id):
        raise HTTPException(status_code=404, detail="Libro no encontrado")


# VULNERABILIDAD INTENCIONAL #6 (diseño):
# Endpoint admin mezclado en el mismo router público.
# No hay separación de superficie de ataque.
@router.post("/exportar")
def exportar(formato: str, user: Annotated[dict, Depends(require_admin)]):
    libro_service.exportar_reporte(formato)
    return {"mensaje": f"Reporte exportado en formato {formato}"}