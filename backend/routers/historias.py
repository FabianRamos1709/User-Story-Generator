from fastapi import APIRouter, Header, HTTPException
from pydantic import BaseModel
from services.taiga_service import obtener_ultimo_id, publicar_userstory, asignar_puntos
from services.ollama_service import generar_historias

router = APIRouter()

class GenerarRequest(BaseModel):
    descripcion: str
    project_id:  int

class PublicarRequest(BaseModel):
    historias:  list
    project_id: int


def _normalizar_escenario(e: dict) -> dict:
    """
    Mapea claves en inglés o variantes al español esperado.
    Garantiza que 'numero', 'titulo', 'contexto', 'evento' y 'resultado' existen.
    """
    return {
        "numero":    e.get("numero")   or e.get("number")  or e.get("num", 0),
        "titulo":    e.get("titulo")   or e.get("title")   or e.get("name",    "Sin título"),
        "contexto":  e.get("contexto") or e.get("context") or e.get("given",   ""),
        "evento":    e.get("evento")   or e.get("event")   or e.get("when")    or e.get("action", ""),
        "resultado": e.get("resultado")or e.get("result")  or e.get("then")    or e.get("outcome", ""),
    }


def _normalizar_historia(h: dict) -> dict:
    """Normaliza claves de la historia y sus escenarios."""
    escenarios_raw = h.get("escenarios") or h.get("scenarios") or h.get("criterios", [])
    return {
        **h,
        "escenarios": [_normalizar_escenario(e) for e in escenarios_raw],
    }


@router.post("/generar")
def generar(req: GenerarRequest, token: str = Header(...)):
    try:
        ultimo    = obtener_ultimo_id(token, req.project_id)
        historias = generar_historias(req.descripcion, ultimo)
        historias = [_normalizar_historia(h) for h in historias]
        return {"historias": historias, "ultimo_id": ultimo}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/lista")
def lista(project_id: int, token: str = Header(...)):
    import requests as req
    from config import TAIGA_URL
    r = req.get(
        f"{TAIGA_URL}/userstories?project={project_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return {"historias": r.json() if r.status_code == 200 else []}


@router.post("/publicar")
def publicar(req: PublicarRequest, token: str = Header(...)):
    creadas = []
    for h in req.historias:
        h = _normalizar_historia(h)

        historia_texto = (
            f"Como un {h['rol']} necesito {h['funcionalidad']} "
            f"con la finalidad de {h['razon']}"
        )
        desc  = f"**ID:** {h['id']}\n\n**Historia:** {historia_texto}\n\n"
        desc += f"**Prioridad:** {h.get('prioridad', 'Media')}\n\n"
        desc += "**Criterios de aceptación:**\n\n"
        desc += "| # | Título | Contexto | Evento | Resultado |\n"
        desc += "|---|--------|----------|--------|-----------|\n"

        for e in h.get("escenarios", []):
            desc += (
                f"| {e['numero']} | {e['titulo']} | "
                f"{e['contexto']} | {e['evento']} | {e['resultado']} |\n"
            )

        story = publicar_userstory(token, req.project_id, {
            "project":     req.project_id,
            "subject":     f"[{h['id']}] {h['titulo']}",
            "description": desc,
            "tags":        [[h.get("prioridad", "Media").lower(), None]],
        })

        if "id" in story:
            asignar_puntos(
                token, story["id"], story.get("version", 1),
                req.project_id, h.get("puntos", 3)
            )
            creadas.append({
                "id":     story["id"],
                "ref":    story.get("ref"),
                "titulo": h["titulo"],
            })
        else:
            creadas.append({
                "error":  story.get("error"),
                "titulo": h["titulo"],
            })

    return {"creadas": creadas}