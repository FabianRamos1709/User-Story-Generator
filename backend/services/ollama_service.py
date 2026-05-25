"""
backend/services/ollama_service.py
────────────────────────────────────
Servicios de generación con Ollama (LLM local).
Optimizado para reducir latencia en generación de HUs.
"""

import json
import ast
import re
import requests
from config import OLLAMA_URL, OLLAMA_MODEL, OLLAMA_TIMEOUT, OLLAMA_TOKENS, OLLAMA_TEMP, FRAMEWORKS

# Tokens recomendados por operación
_TOKENS_HU   = 3000   # 3 HUs completas con 4 escenarios cada una
_TOKENS_TASK = 800    # tareas técnicas
_TOKENS_CRUD = 2000   # CRUD con código

_MAX_HUS = 3          # límite de historias por generación


def _llamar_ollama(prompt: str, tokens: int = OLLAMA_TOKENS) -> str:
    try:
        r = requests.post(OLLAMA_URL, json={
            "model":      OLLAMA_MODEL,
            "format":     "json",
            "keep_alive": "2m",   # libera la GPU si está inactivo
            "options": {
                "num_predict": tokens,
                "temperature": OLLAMA_TEMP,
                "num_ctx":     2048,   # ventana de contexto ajustada — no más grande de lo necesario
            },
            "prompt": prompt,
            "stream": False,
        }, timeout=OLLAMA_TIMEOUT)
        texto = r.json().get("response", "")
        print(f"=== OLLAMA RAW ({len(texto)} chars) ===")
        print(texto[:800])
        print("=== FIN RAW ===")
        return texto
    except requests.exceptions.Timeout:
        raise Exception("Timeout: Ollama tardó demasiado")
    except requests.exceptions.ConnectionError:
        raise Exception("No se pudo conectar a Ollama")


def _reparar_json_truncado(texto: str) -> str:
    """
    Intenta cerrar un JSON truncado a mitad de generación.
    Descarta el último objeto incompleto y cierra la estructura.
    """
    ultimo_completo = -1
    profundidad = 0
    en_string = False
    escape = False

    for i, c in enumerate(texto):
        if escape:
            escape = False
            continue
        if c == '\\' and en_string:
            escape = True
            continue
        if c == '"':
            en_string = not en_string
            continue
        if en_string:
            continue
        if c in '{[':
            profundidad += 1
        elif c in '}]':
            profundidad -= 1
            if profundidad == 1:
                ultimo_completo = i

    if ultimo_completo == -1:
        return texto

    texto_reparado = texto[:ultimo_completo + 1]

    abiertos = []
    en_string = False
    escape = False
    for c in texto_reparado:
        if escape:
            escape = False
            continue
        if c == '\\' and en_string:
            escape = True
            continue
        if c == '"':
            en_string = not en_string
            continue
        if en_string:
            continue
        if c in '{[':
            abiertos.append(c)
        elif c in '}]':
            if abiertos:
                abiertos.pop()

    cierre = "".join('}' if c == '{' else ']' for c in reversed(abiertos))
    print(f"JSON reparado: truncado en char {len(texto)}, recuperado hasta char {ultimo_completo + 1}")
    return texto_reparado + cierre


def _limpiar_json(texto: str) -> str:
    """Limpia el texto y repara JSON truncado antes de parsear."""
    texto = texto.strip()
    if texto.startswith("```"):
        partes = texto.split("```")
        if len(partes) >= 2:
            texto = partes[1]
            if texto.startswith("json"):
                texto = texto[4:]
    texto = texto.strip()

    if texto and not texto.rstrip().endswith("}"):
        texto = _reparar_json_truncado(texto)

    return texto


def _parse_json_flexible(texto: str):
    """Intenta parsear JSON tolerante a comillas simples u otros wrappers.
    1) Intenta `json.loads`
    2) Si falla, intenta `ast.literal_eval` sobre el texto limpio
    3) Como último recurso, intenta normalizar comillas simples a dobles de forma conservadora
    Devuelve un objeto Python (dict/list) o lanza una excepción si no se puede parsear.
    """
    # Primer intento: json estándar
    try:
        return json.loads(texto)
    except json.JSONDecodeError:
        pass

    # Segundo intento: literal_eval para dicts con comillas simples
    try:
        return ast.literal_eval(texto)
    except Exception:
        pass

    # Tercer intento: reemplazo conservador de comillas simples por dobles
    try:
        s = texto.strip()
        s = re.sub(r"^```\w*|```$", "", s)
        s = re.sub(r"(?<=[:\[,\{\s])'([^']*)'(?=[,\]\}\s])", r'"\1"', s)
        s = re.sub(r"'([^']*)'(?=:)", r'"\1"', s)
        return json.loads(s)
    except Exception as e:
        raise json.JSONDecodeError(f"No se pudo parsear JSON flexible: {e}", texto, 0)


def _buscar_lista(datos: dict) -> list:
    """Busca una lista en cualquier clave del dict."""
    for key, val in datos.items():
        if isinstance(val, list) and val:
            print(f"Lista encontrada en clave: '{key}'")
            return val
    return []


def _formatear_id(num: int) -> str:
    return f"HU-{num:04d}-0001"


def generar_historias(descripcion: str, ultimo_id: int) -> list:
    siguiente = ultimo_id + 1
    ids = ", ".join(f"HU-{siguiente+i:04d}-0001" for i in range(_MAX_HUS))

    prompt = f"""Experto en Scrum. Genera EXACTAMENTE {_MAX_HUS} historias de usuario JSON para: "{descripcion}"

IMPORTANTE: genera SOLO {_MAX_HUS} historias. IDs a usar: {ids}

Responde SOLO con este JSON:
{{"historias": [
  {{
    "id": "HU-{siguiente:04d}-0001",
    "titulo": "titulo especifico",
    "rol": "tipo de usuario",
    "funcionalidad": "verbo en infinitivo",
    "razon": "beneficio concreto",
    "escenarios": [
      {{"numero": 1, "titulo": "caso exitoso",  "contexto": "en caso que ...", "evento": "cuando ...", "resultado": "el sistema ..."}},
      {{"numero": 2, "titulo": "caso de error", "contexto": "en caso que ...", "evento": "cuando ...", "resultado": "el sistema ..."}},
      {{"numero": 3, "titulo": "caso borde",    "contexto": "en caso que ...", "evento": "cuando ...", "resultado": "el sistema ..."}}
    ],
    "puntos": 5,
    "prioridad": "Alta"
  }},
  {{"id": "HU-{siguiente+1:04d}-0001", "titulo": "...", "rol": "...", "funcionalidad": "...", "razon": "...", "escenarios": [{{"numero":1,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}},{{"numero":2,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}},{{"numero":3,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}}], "puntos": 3, "prioridad": "Media"}},
  {{"id": "HU-{siguiente+2:04d}-0001", "titulo": "...", "rol": "...", "funcionalidad": "...", "razon": "...", "escenarios": [{{"numero":1,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}},{{"numero":2,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}},{{"numero":3,"titulo":"...","contexto":"...","evento":"...","resultado":"..."}}], "puntos": 2, "prioridad": "Baja"}}
]}}
Puntos: 1,2,3,5,8,13. Prioridad: Alta/Media/Baja. Todo especifico para: "{descripcion[:80]}" """

    texto = _llamar_ollama(prompt, tokens=_TOKENS_HU)

    if len(texto) >= _TOKENS_HU * 3:
        print(f"ADVERTENCIA: respuesta cerca del limite de tokens ({len(texto)} chars)")

    try:
        texto     = _limpiar_json(texto)
        datos     = _parse_json_flexible(texto)
        historias = datos.get("historias", [])

        if not historias:
            historias = _buscar_lista(datos)

        # Recortar al máximo permitido y asignar IDs correctos
        historias = historias[:_MAX_HUS]
        for i, h in enumerate(historias):
            h["id"] = _formatear_id(siguiente + i)

        return historias

    except Exception as e:
        print(f"Error JSON historias: {e}")
        print(f"Texto completo: {texto}")
        raise Exception(f"Error al parsear respuesta del modelo: {e}")


def generar_tareas(historia: dict) -> list:
    historia_texto = f"Como un {historia['rol']} necesito {historia['funcionalidad']} para {historia['razon']}"
    titulo         = historia.get('titulo', '')

    # Prompt compacto para tareas
    prompt = f"""Experto en ingeniería ágil. Genera tareas técnicas para esta historia:

Historia: {historia_texto}
Título: {titulo}

Responde SOLO con JSON (sin texto extra):
{{"tareas": [
  {{"titulo": "tarea tecnica especifica", "descripcion": "que hacer y como, en 1-2 oraciones"}},
  {{"titulo": "tarea tecnica especifica", "descripcion": "que hacer y como, en 1-2 oraciones"}},
  {{"titulo": "tarea tecnica especifica", "descripcion": "que hacer y como, en 1-2 oraciones"}}
]}}
Minimo 3 tareas, maximo 6. Sin ejemplos externos."""

    texto = _llamar_ollama(prompt, tokens=_TOKENS_TASK)

    try:
        texto  = _limpiar_json(texto)
        datos  = _parse_json_flexible(texto)
        tareas = datos.get("tareas", [])

        if not tareas:
            tareas = _buscar_lista(datos)

        return tareas

    except Exception as e:
        print(f"Error JSON tareas: {e}")
        print(f"Texto completo: {texto}")
        raise Exception(f"Error al parsear tareas: {e}")


def generar_crud(historia: dict, framework: str, nivel: str) -> list:
    historia_texto = f"Como un {historia['rol']} necesito {historia['funcionalidad']} para {historia['razon']}"
    extension      = FRAMEWORKS.get(framework, "python")
    titulo         = historia.get('titulo', 'recurso')
    recurso        = titulo.lower().replace(' ', '_')
    modelo         = titulo.title().replace(' ', '')

    ejemplos = {
        "FastAPI": f"""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db

router = APIRouter()

@router.get("/{recurso}")
def listar_{recurso}(db: Session = Depends(get_db)):
    return db.query({modelo}).all()

@router.get("/{recurso}/{{id}}")
def obtener_{recurso}(id: int, db: Session = Depends(get_db)):
    item = db.query({modelo}).filter({modelo}.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{modelo} no encontrado")
    return item

@router.post("/{recurso}", status_code=201)
def crear_{recurso}(data: {modelo}Schema, db: Session = Depends(get_db)):
    item = {modelo}(**data.dict())
    db.add(item)
    db.commit()
    db.refresh(item)
    return item

@router.put("/{recurso}/{{id}}")
def actualizar_{recurso}(id: int, data: {modelo}Schema, db: Session = Depends(get_db)):
    item = db.query({modelo}).filter({modelo}.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{modelo} no encontrado")
    for k, v in data.dict(exclude_unset=True).items():
        setattr(item, k, v)
    db.commit()
    db.refresh(item)
    return item

@router.delete("/{recurso}/{{id}}")
def eliminar_{recurso}(id: int, db: Session = Depends(get_db)):
    item = db.query({modelo}).filter({modelo}.id == id).first()
    if not item:
        raise HTTPException(status_code=404, detail="{modelo} no encontrado")
    db.delete(item)
    db.commit()
    return {{"ok": True}}
""",
        "Express": f"""
const express = require('express');
const router = express.Router();
const {modelo}Model = require('../models/{modelo}');

router.get('/{recurso}', async (req, res) => {{
    try {{
        const items = await {modelo}Model.findAll();
        res.json(items);
    }} catch (err) {{ res.status(500).json({{ error: err.message }}); }}
}});

router.get('/{recurso}/:id', async (req, res) => {{
    try {{
        const item = await {modelo}Model.findByPk(req.params.id);
        if (!item) return res.status(404).json({{ error: '{modelo} no encontrado' }});
        res.json(item);
    }} catch (err) {{ res.status(500).json({{ error: err.message }}); }}
}});

router.post('/{recurso}', async (req, res) => {{
    try {{
        const item = await {modelo}Model.create(req.body);
        res.status(201).json(item);
    }} catch (err) {{ res.status(400).json({{ error: err.message }}); }}
}});

router.put('/{recurso}/:id', async (req, res) => {{
    try {{
        await {modelo}Model.update(req.body, {{ where: {{ id: req.params.id }} }});
        res.json({{ ok: true }});
    }} catch (err) {{ res.status(400).json({{ error: err.message }}); }}
}});

router.delete('/{recurso}/:id', async (req, res) => {{
    try {{
        await {modelo}Model.destroy({{ where: {{ id: req.params.id }} }});
        res.json({{ ok: true }});
    }} catch (err) {{ res.status(500).json({{ error: err.message }}); }}
}});

module.exports = router;
""",
    }

    ejemplo = ejemplos.get(framework, ejemplos["FastAPI"])

    prompt = f"""Experto en {framework}. Genera endpoints CRUD para:

Historia: {historia_texto}
Recurso: {titulo}
Nivel: {nivel}

Usa este ejemplo como base:
{ejemplo}

Responde SOLO con JSON:
{{"tareas": [
  {{"titulo": "GET /{recurso} - Listar {titulo}", "descripcion": "Endpoint para listar.", "codigo": "# codigo GET real aqui"}},
  {{"titulo": "POST /{recurso} - Crear {titulo}", "descripcion": "Endpoint para crear.", "codigo": "# codigo POST real aqui"}},
  {{"titulo": "PUT /{recurso}/{{id}} - Actualizar {titulo}", "descripcion": "Endpoint para actualizar.", "codigo": "# codigo PUT real aqui"}},
  {{"titulo": "DELETE /{recurso}/{{id}} - Eliminar {titulo}", "descripcion": "Endpoint para eliminar.", "codigo": "# codigo DELETE real aqui"}}
]}}
Codigo real y funcional. Sin placeholders."""

    for intento in range(2):
        try:
            print(f"CRUD intento {intento + 1} para {historia.get('id')}")
            response = requests.post(OLLAMA_URL, json={
                "model":      OLLAMA_MODEL,
                "format":     "json",
                "keep_alive": "2m",
                "options": {
                    "num_predict": _TOKENS_CRUD,
                    "temperature": 0.1,
                    "num_ctx":     3072,
                },
                "prompt": prompt,
                "stream": False,
            }, timeout=300)

            texto  = _limpiar_json(response.json().get("response", ""))
            print(f"CRUD raw: {texto[:400]}")
            datos  = _parse_json_flexible(texto)
            tareas = datos.get("tareas", [])

            if not tareas:
                tareas = _buscar_lista(datos)

            if tareas:
                for t in tareas:
                    codigo = t.pop("codigo", t.pop("code", ""))
                    desc   = t.get("descripcion", t.get("description", ""))
                    if "title" in t and "titulo" not in t:
                        t["titulo"] = t.pop("title")
                    if "description" in t and "descripcion" not in t:
                        t["descripcion"] = t.pop("description")
                    if codigo and "# codigo" not in codigo and len(codigo) > 20:
                        t["descripcion"] = f"{desc}\n\n```{extension}\n{codigo}\n```"
                    else:
                        t["descripcion"] = f"{desc}\n\n```{extension}\n{ejemplo.strip()}\n```"
                return tareas

            print(f"Intento {intento + 1} sin tareas")

        except requests.exceptions.Timeout:
            print(f"Timeout intento {intento + 1}")
            if intento == 1:
                raise Exception("Timeout al generar CRUD")
        except Exception as e:
            print(f"Error JSON CRUD intento {intento + 1}: {e}")
            if intento == 1:
                raise Exception("Error al parsear CRUD")

    raise Exception("No se generaron endpoints después de 2 intentos")


def verificar_ollama() -> bool:
    try:
        r = requests.get("http://localhost:11434/api/tags", timeout=3)
        return r.status_code == 200
    except Exception:
        return False
