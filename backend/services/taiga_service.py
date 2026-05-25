"""
backend/services/taiga_service.py
──────────────────────────────────
Servicios de comunicación con la API de Taiga.
"""

import requests
from config import TAIGA_URL


def autenticar(username: str, password: str) -> dict:
    r = requests.post(f"{TAIGA_URL}/auth", json={
        "type": "normal", "username": username, "password": password
    })
    return r.json()


def renovar_token(token: str) -> str:
    r = requests.post(f"{TAIGA_URL}/auth/refresh", json={"refresh": token})
    if r.status_code == 200:
        return r.json().get("access", token)
    return token


def listar_proyectos(token: str, user_id: int) -> list:
    r = requests.get(
        f"{TAIGA_URL}/projects?member={user_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return r.json() if r.status_code == 200 else []


def crear_proyecto(token: str, nombre: str, descripcion: str, es_scrum: bool) -> dict:
    r = requests.post(
        f"{TAIGA_URL}/projects",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json={
            "name": nombre, "description": descripcion, "is_private": True,
            "is_backlog_activated": es_scrum, "is_kanban_activated": not es_scrum,
            "is_issues_activated": True, "is_wiki_activated": False,
        }
    )
    return r.json()


def obtener_ultimo_id(token: str, project_id: int) -> int:
    r = requests.get(
        f"{TAIGA_URL}/userstories?project={project_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    if r.status_code != 200:
        return 0
    ultimo = 0
    for h in r.json():
        subject = h.get("subject", "")
        if subject.startswith("[HU-"):
            try:
                num = int(subject[1:].split("]")[0].split("-")[1])
                if num > ultimo:
                    ultimo = num
            except:
                pass
    return ultimo


def publicar_userstory(token: str, project_id: int, payload: dict) -> dict:
    r = requests.post(
        f"{TAIGA_URL}/userstories",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload
    )
    return r.json() if r.status_code == 201 else {"error": r.text}


def asignar_puntos(token: str, story_id: int, version: int, project_id: int, puntos: int) -> bool:
    puntos_r = requests.get(
        f"{TAIGA_URL}/points?project={project_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    todos = puntos_r.json() if puntos_r.status_code == 200 else []
    punto_id = next((p["id"] for p in todos if int(p.get("value") or 0) == puntos), None)
    if not punto_id and todos:
        punto_id = todos[0]["id"]

    project_r = requests.get(
        f"{TAIGA_URL}/projects/{project_id}",
        headers={"Authorization": f"Bearer {token}"}
    ).json()
    roles = [r["id"] for r in project_r.get("roles", []) if r.get("computable")]

    if punto_id and roles:
        r = requests.patch(
            f"{TAIGA_URL}/userstories/{story_id}",
            headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
            json={"points": {str(rid): punto_id for rid in roles}, "version": version}
        )
        return r.status_code == 200
    return False


def obtener_miembros(token: str, project_id: int) -> list:
    r = requests.get(
        f"{TAIGA_URL}/projects/{project_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return r.json().get("members", []) if r.status_code == 200 else []


def obtener_estados_tarea(token: str, project_id: int) -> list:
    r = requests.get(
        f"{TAIGA_URL}/task-statuses?project={project_id}",
        headers={"Authorization": f"Bearer {token}"}
    )
    return r.json() if r.status_code == 200 else []


def publicar_tarea(token: str, payload: dict) -> dict:
    r = requests.post(
        f"{TAIGA_URL}/tasks",
        headers={"Authorization": f"Bearer {token}", "Content-Type": "application/json"},
        json=payload
    )
    return r.json() if r.status_code == 201 else {"error": r.text}
