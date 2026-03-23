from fastapi import APIRouter, HTTPException, Depends, Query
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from typing import Annotated
import jwt

from src.schemas.libro import LibroCreate, LibroResponse
from src.services import libro_service
from src.services.auth_service import verificar_token

router = APIRouter(prefix="/api/libros", tags=["libros"])
router_admin = APIRouter(prefix="/admin/libros", tags=["admin"])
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


# --- Superficie pública ---

@router.get("/", response_model=list[LibroResponse])
def listar_libros():
    return libro_service.obtener_todos()


@router.get("/buscar/autor", response_model=list[LibroResponse])
def buscar_por_autor(
    autor: Annotated[str, Query(min_length=1, max_length=100)]
):
    # Validación de longitud aplicada — request con autor > 100 chars → 422
    return libro_service.buscar_por_autor(autor)


@router.get("/{libro_id}", response_model=LibroResponse)
def obtener_libro(libro_id: int):
    libro = libro_service.obtener_por_id(libro_id)
    if not libro:
        raise HTTPException(status_code=404, detail="Libro no encontrado")
    return libro


# --- Superficie autenticada ---

@router.post("/", response_model=LibroResponse, status_code=201)
def crear_libro(libro: LibroCreate, user: Annotated[dict, Depends(get_current_user)]):
    libro_id = libro_service.crear(libro.titulo, libro.autor, libro.anio)
    return libro_service.obtener_por_id(libro_id)


# --- Superficie admin (router separado, prefijo /admin) ---

@router_admin.delete("/{libro_id}", status_code=204)
def eliminar_libro(libro_id: int, user: Annotated[dict, Depends(require_admin)]):
    if not libro_service.eliminar(libro_id):
        raise HTTPException(status_code=404, detail="Libro no encontrado")


@router_admin.post("/exportar")
def exportar(formato: str, user: Annotated[dict, Depends(require_admin)]):
    libro_service.exportar_reporte(formato)
    return {"mensaje": f"Reporte exportado en formato {formato}"}