"""
backend/services/ollama_service.py
────────────────────────────────────
Servicios de generación con Ollama (LLM local).
"""

import json
import requests
from config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_TOKENS, OLLAMA_TEMP, FRAMEWORKS


def _llamar_ollama(prompt: str, tokens: int = OLLAMA_TOKENS) -> str:
    try:
        r = requests.post(OLLAMA_URL, json={
            "model": OLLAMA_MODEL, "format": "json",
            "options": {"num_predict": tokens, "temperature": OLLAMA_TEMP},
            "prompt": prompt, "stream": False
        }, timeout=OLLAMA_TIMEOUT)
        return r.json().get("response", "")
    except requests.exceptions.Timeout:
        raise Exception("Timeout: Ollama tardó demasiado")
    except requests.exceptions.ConnectionError:
        raise Exception("No se pudo conectar a Ollama")


def _formatear_id(num: int) -> str:
    return f"HU-{num:04d}-0001"


def generar_historias(descripcion: str, ultimo_id: int) -> list:
    siguiente = ultimo_id + 1
    prompt = f"""
Eres un experto en ingeniería de software ágil y Scrum.
Genera historias de usuario en JSON para EXACTAMENTE esta funcionalidad:

Funcionalidad: {descripcion}

IMPORTANTE:
- Las historias deben ser ESPECÍFICAS para "{descripcion}"
- NO uses ejemplos de registro de usuarios ni otras funcionalidades
- Cada historia debe cubrir un aspecto diferente de "{descripcion}"
- Los escenarios deben ser situaciones reales de la funcionalidad descrita

JSON requerido:
{{
    "historias": [
        {{
            "id": "HU-{siguiente:04d}-0001",
            "titulo": "titulo especifico relacionado con: {descripcion[:50]}",
            "rol": "tipo de usuario que realiza esta accion",
            "funcionalidad": "verbo en infinitivo especifico para esta funcionalidad",
            "razon": "beneficio concreto que obtiene",
            "escenarios": [
                {{
                    "numero": 1,
                    "titulo": "escenario exitoso especifico",
                    "contexto": "en caso que [contexto especifico de {descripcion[:30]}]",
                    "evento": "cuando [accion especifica]",
                    "resultado": "el sistema [resultado especifico]"
                }},
                {{
                    "numero": 2,
                    "titulo": "escenario de error o caso borde",
                    "contexto": "en caso que [contexto de error especifico]",
                    "evento": "cuando [accion con datos invalidos]",
                    "resultado": "el sistema [manejo del error]"
                }},
                {{
                    "numero": 3,
                    "titulo": "escenario de validacion",
                    "contexto": "en caso que [contexto de validacion]",
                    "evento": "cuando [accion de validacion]",
                    "resultado": "el sistema [resultado de validacion]"
                }},
                {{
                    "numero": 4,
                    "titulo": "escenario adicional",
                    "contexto": "en caso que [otro contexto relevante]",
                    "evento": "cuando [otra accion]",
                    "resultado": "el sistema [otro resultado]"
                }}
            ],
            "puntos": 5,
            "prioridad": "Alta"
        }}
    ]
}}

Genera las historias necesarias con IDs secuenciales desde HU-{siguiente:04d}-0001.
Puntos: 1,2,3,5,8,13. Prioridad: Alta/Media/Baja.
Solo JSON, sin texto adicional. Todo debe ser específico para: {descripcion}
    """
    texto = _llamar_ollama(prompt)
    try:
        datos = json.loads(texto)
        historias = datos.get("historias", [])
        for i, h in enumerate(historias):
            h["id"] = _formatear_id(siguiente + i)
        return historias
    except json.JSONDecodeError:
        raise Exception("Error al parsear respuesta del modelo")


def generar_tareas(historia: dict) -> list:
    historia_texto = f"Como un {historia['rol']} necesito {historia['funcionalidad']} para {historia['razon']}"
    
    prompt = f"""
    Eres un experto en ingeniería de software ágil.
    Genera tareas técnicas para implementar EXACTAMENTE esta historia de usuario:

    Historia: {historia_texto}
    Título: {historia.get('titulo', '')}

    IMPORTANTE:
    - Las tareas deben ser ESPECÍFICAS para "{historia.get('funcionalidad', '')}"
    - NO uses ejemplos de otras funcionalidades
    - Cada tarea debe ser una actividad técnica concreta relacionada con "{historia.get('titulo', '')}"
    - "titulo": acción técnica en infinitivo relacionada con la historia
    - "descripcion": qué hacer y cómo, en 1-2 oraciones

    JSON requerido:
    {{
        "tareas": [
            {{
                "titulo": "tarea técnica específica para {historia.get('titulo', '')}",
                "descripcion": "descripción concreta de cómo implementarla"
            }}
        ]
    }}

    Solo JSON. Mínimo 3 tareas, máximo 6. Sin ejemplos externos.
        """

    texto = _llamar_ollama(prompt, tokens=1000)
    try:
        datos = json.loads(texto)
        tareas = datos.get("tareas", [])
        if not tareas:
            for key, val in datos.items():
                if isinstance(val, list) and val:
                    tareas = val
                    break
        return tareas
    except:
        raise Exception("Error al generar tareas")

def generar_crud(historia: dict, framework: str, nivel: str) -> list:
    historia_texto = f"Como un {historia['rol']} necesito {historia['funcionalidad']} para {historia['razon']}"
    extension      = FRAMEWORKS.get(framework, "python")
    titulo         = historia.get('titulo', 'recurso')
    recurso        = titulo.lower().replace(' ', '_')

    # Ejemplos reales por framework
    ejemplos = {
        "FastAPI": f"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

router = APIRouter()

@router.get("/{recurso}")
def listar_{recurso}(db: Session = Depends(get_db)):
    return db.query({titulo.title().replace(' ','')}).all()

@router.post("/{recurso}")
def crear_{recurso}(data: {titulo.title().replace(' ','')}Schema, db: Session = Depends(get_db)):
    item = {titulo.title().replace(' ','')}(**data.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.put("/{recurso}/{{id}}")
def actualizar_{recurso}(id: int, data: {titulo.title().replace(' ','')}Schema, db: Session = Depends(get_db)):
    item = db.query({titulo.title().replace(' ','')}).filter_by(id=id).first()
    for k, v in data.dict().items():
        setattr(item, k, v)
    db.commit()
    return item

@router.delete("/{recurso}/{{id}}")
def eliminar_{recurso}(id: int, db: Session = Depends(get_db)):
    item = db.query({titulo.title().replace(' ','')}).filter_by(id=id).first()
    db.delete(item)
    db.commit()
    return {{"ok": True}}
""",
        "Express": f"""
const express = require('express');
const router = express.Router();

router.get('/{recurso}', async (req, res) => {{
    const items = await {titulo.title().replace(' ','')}Model.findAll();
    res.json(items);
}});

router.post('/{recurso}', async (req, res) => {{
    const item = await {titulo.title().replace(' ','')}Model.create(req.body);
    res.status(201).json(item);
}});

router.put('/{recurso}/:id', async (req, res) => {{
    await {titulo.title().replace(' ','')}Model.update(req.body, {{ where: {{ id: req.params.id }} }});
    res.json({{ ok: true }});
}});

router.delete('/{recurso}/:id', async (req, res) => {{
    await {titulo.title().replace(' ','')}Model.destroy({{ where: {{ id: req.params.id }} }});
    res.json({{ ok: true }});
}});

module.exports = router;
""",
    }

    ejemplo = ejemplos.get(framework, ejemplos["FastAPI"])

    prompt = f"""
Eres un experto en {framework}.
Genera endpoints CRUD COMPLETOS y FUNCIONALES para esta historia:

Historia: {historia_texto}
Recurso: {titulo}
Nivel: {nivel}

IMPORTANTE:
- Genera código REAL y FUNCIONAL, NO placeholders
- El recurso es "{titulo}", NO usuarios ni otros ejemplos
- Adapta el código al contexto de "{historia.get('funcionalidad', '')}"
- Usa este estilo de código como referencia:

{ejemplo}

Responde SOLO con este JSON:
{{
    "tareas": [
        {{
            "titulo": "GET /{recurso} - Listar {titulo}",
            "descripcion": "Endpoint para listar todos los {titulo}.",
            "codigo": "# aqui va el codigo GET real para {titulo}"
        }},
        {{
            "titulo": "POST /{recurso} - Crear {titulo}",
            "descripcion": "Endpoint para crear un nuevo {titulo}.",
            "codigo": "# aqui va el codigo POST real para {titulo}"
        }},
        {{
            "titulo": "PUT /{recurso}/{{id}} - Actualizar {titulo}",
            "descripcion": "Endpoint para actualizar un {titulo} existente.",
            "codigo": "# aqui va el codigo PUT real para {titulo}"
        }},
        {{
            "titulo": "DELETE /{recurso}/{{id}} - Eliminar {titulo}",
            "descripcion": "Endpoint para eliminar un {titulo}.",
            "codigo": "# aqui va el codigo DELETE real para {titulo}"
        }}
    ]
}}
Solo JSON con código real y funcional. Sin placeholders.
    """

    for intento in range(2):
        try:
            print(f"CRUD intento {intento + 1} para {historia.get('id')}")
            response = requests.post(OLLAMA_URL, json={
                "model":   OLLAMA_MODEL,
                "format":  "json",
                "options": {"num_predict": 2000, "temperature": 0.1},
                "prompt":  prompt,
                "stream":  False
            }, timeout=300)

            texto = response.json().get("response", "")
            print(f"CRUD raw: {texto[:300]}")

            datos  = json.loads(texto)
            tareas = datos.get("tareas", [])

            if not tareas:
                for key, val in datos.items():
                    if isinstance(val, list) and val:
                        tareas = val
                        break

            if tareas:
                for t in tareas:
                    codigo = t.pop("codigo", t.pop("code", ""))
                    desc   = t.get("descripcion", t.get("description", ""))
                    if "title" in t and "titulo" not in t:
                        t["titulo"] = t.pop("title")
                    if "description" in t and "descripcion" not in t:
                        t["descripcion"] = t.pop("description")
                    if codigo and "# aqui va" not in codigo and "# codigo" not in codigo:
                        t["descripcion"] = f"{desc}\n\n```{extension}\n{codigo}\n```"
                    else:
                        # Si el modelo puso placeholder, usar el ejemplo real
                        t["descripcion"] = f"{desc}\n\n```{extension}\n{ejemplo.strip()}\n```"
                return tareas

            print(f"Intento {intento + 1} sin tareas")

        except requests.exceptions.Timeout:
            if intento == 1:
                raise Exception("Timeout al generar CRUD")
        except json.JSONDecodeError as e:
            if intento == 1:
                raise Exception("Error al parsear CRUD")

    raise Exception("No se generaron endpoints después de 2 intentos")

def verificar_ollama() -> bool:
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=3)
        return r.status_code == 200
    except:
        return False
