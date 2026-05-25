from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from services.ollama_service import generar_crud
import asyncio
import traceback

router = APIRouter()

class CrudRequest(BaseModel):
    historia:  dict
    framework: str
    nivel:     str

@router.post("/generar")
async def generar(req: CrudRequest):
    try:
        # Ejecutar en thread separado para no bloquear el event loop
        tareas = await asyncio.get_event_loop().run_in_executor(
            None,
            generar_crud,
            req.historia,
            req.framework,
            req.nivel
        )
        return {"tareas": tareas}
    except Exception as e:
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))