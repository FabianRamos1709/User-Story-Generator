from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.taiga_service import autenticar
from services.ollama_service import verificar_ollama

router = APIRouter()

class LoginRequest(BaseModel):
    username: str
    password: str

@router.post("/login")
def login(req: LoginRequest):
    data = autenticar(req.username, req.password)
    if not data.get("auth_token"):
        raise HTTPException(status_code=401, detail="Credenciales inválidas")
    return {
        "token":     data["auth_token"],
        "user_id":   data["id"],
        "full_name": data.get("full_name", req.username),
        "username":  data.get("username", req.username),
    }

@router.get("/ollama-status")
def ollama_status():
    return {"activo": verificar_ollama()}
