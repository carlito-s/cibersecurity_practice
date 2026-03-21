from fastapi import APIRouter, HTTPException, status
from src.schemas.auth import LoginRequest, TokenResponse
from src.services.auth_service import verificar_credenciales, crear_token

router = APIRouter(prefix="/api/auth", tags=["auth"])


@router.post("/login", response_model=TokenResponse)
def login(data: LoginRequest):
    usuario = verificar_credenciales(data.username, data.password)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Credenciales incorrectas",
        )
    token = crear_token(usuario["id"], usuario["username"], usuario["rol"])
    return TokenResponse(token=token)