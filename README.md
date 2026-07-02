# RAGT — RAG Template

Plantilla base para construir sistemas RAG con modelos locales con Ollama y Qdrant como base de datos vectorial. (Se añadirán otras fuentes de modelos además de ollama)

## Requisitos

- Python 3.10+
- [Ollama](https://ollama.com) corriendo localmente
- [uv](https://github.com/astral-sh/uv)

## Instalación

```bash
git clone https://github.com/usuario/ragt
cd ragt
uv sync
```

## Uso

1. Coloca tus PDFs en `input_docs/`
2. Configura `config.yaml` con tus modelos y rutas
3. Ejecuta:

```bash
uv run python main.py
```

## Estructura

```
procesar_documentos → db_vectorial → gestionar_archivos
                                            ↓
                          main → ollama_connection → rag
```