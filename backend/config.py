"""
backend/config.py
─────────────────
Configuración global del backend.
"""

TAIGA_URL      = "https://api.taiga.io/api/v1"
OLLAMA_URL     = "http://localhost:11434/api/generate"
OLLAMA_MODEL   = "llama3.2:3b"
OLLAMA_TIMEOUT = 600
OLLAMA_TOKENS  = 2000
OLLAMA_TEMP    = 0.5

FRAMEWORKS = {
    "FastAPI":      "python",
    "Django REST":  "python",
    "Express":      "javascript",
    "Spring Boot":  "java",
    "Laravel":      "php",
    "NestJS":       "typescript",
    "Flask":        "python",
}
