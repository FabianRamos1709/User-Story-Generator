from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from services.taiga_service import listar_proyectos, crear_proyecto, obtener_miembros, obtener_estados_tarea

router = APIRouter()

class ProyectoRequest(BaseModel):
    nombre:      str
    descripcion: str
    es_scrum:    bool = True

@router.get("/")
def get_proyectos(token: str = Header(...), user_id: int = Header(...)):
    return listar_proyectos(token, user_id)

@router.post("/")
def post_proyecto(req: ProyectoRequest, token: str = Header(...)):
    data = crear_proyecto(token, req.nombre, req.descripcion, req.es_scrum)
    if "id" not in data:
        raise HTTPException(status_code=400, detail=data)
    return data

@router.get("/{project_id}/miembros")
def get_miembros(project_id: int, token: str = Header(...)):
    return obtener_miembros(token, project_id)

@router.get("/{project_id}/estados-tarea")
def get_estados(project_id: int, token: str = Header(...)):
    return obtener_estados_tarea(token, project_id)
