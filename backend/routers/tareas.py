from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from services.taiga_service import publicar_tarea
from services.ollama_service import generar_tareas

router = APIRouter()

class GenerarTareasRequest(BaseModel):
    historia: dict

class PublicarTareasRequest(BaseModel):
    tareas:       list
    project_id:   int
    userstory_id: int

@router.post("/generar")
def generar(req: GenerarTareasRequest):
    try:
        tareas = generar_tareas(req.historia)
        return {"tareas": tareas}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/publicar")
def publicar(req: PublicarTareasRequest, token: str = Header(...)):
    creadas = []
    for t in req.tareas:
        payload = {
            "project":    req.project_id,
            "user_story": req.userstory_id,
            "subject":    t["titulo"],
            "description": t.get("descripcion", ""),
        }
        if t.get("asignado_id"):
            payload["assigned_to"] = t["asignado_id"]
        if t.get("estado_id"):
            payload["status"] = t["estado_id"]

        result = publicar_tarea(token, payload)
        if "id" in result:
            creadas.append({"id": result["id"], "ref": result.get("ref"), "titulo": t["titulo"]})
        else:
            creadas.append({"error": result.get("error"), "titulo": t["titulo"]})

    return {"creadas": creadas}
