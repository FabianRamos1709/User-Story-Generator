"""
backend/main.py
───────────────
Servidor FastAPI principal del Generador de HU para Taiga.
Expone endpoints REST consumidos por el frontend React.
"""

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routers import auth, proyectos, historias, tareas, crud

app = FastAPI(
    title="HU Generator API",
    description="API para generar historias de usuario y publicarlas en Taiga",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router,       prefix="/api/auth",       tags=["Auth"])
app.include_router(proyectos.router,  prefix="/api/proyectos",  tags=["Proyectos"])
app.include_router(historias.router,  prefix="/api/historias",  tags=["Historias"])
app.include_router(tareas.router,     prefix="/api/tareas",     tags=["Tareas"])
app.include_router(crud.router,       prefix="/api/crud",       tags=["CRUD"])

@app.get("/api/health")
def health():
    return {"status": "ok"}
