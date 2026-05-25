# 🤖 HU Generator — Interfaz Web

Aplicación web para generar historias de usuario, tareas y código CRUD,
publicándolos directamente en Taiga usando un LLM local (Ollama).

---

## 🚀 Inicio rápido (Windows)

```bash
# Doble clic en:
start.bat
```

Luego abre: **http://localhost:5173**

---

## 📁 Estructura

```
app/
├── start.bat              # Arranca todo con doble clic
├── backend/               # FastAPI (puerto 8000)
│   ├── main.py
│   ├── config.py
│   ├── requirements.txt
│   ├── routers/           # auth, proyectos, historias, tareas, crud
│   └── services/          # taiga_service, ollama_service
└── frontend/              # React + Vite (puerto 5173)
    ├── index.html
    └── src/
        ├── pages/         # Login, Generar, Proyectos, Historias
        ├── components/    # Layout
        └── api/           # cliente axios
```

---

## ⚙️ Requisitos

- Python 3.10+ con pip
- Node.js 18+
- Ollama corriendo con `ollama serve`
- Modelo descargado: `ollama pull llama3.2:3b`

---

## 🔧 Instalación manual

### Backend
```bash
cd backend
pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

### Frontend
```bash
cd frontend
npm install
npm run dev
```

---

## 🌐 URLs

| Servicio | URL |
|---|---|
| Frontend | http://localhost:5173 |
| Backend API | http://localhost:8000 |
| API Docs | http://localhost:8000/docs |
