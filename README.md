# Sistema RAG Local con Detección de Intenciones

Este es un sistema local de generación aumentada por recuperación (RAG) que procesa documentos PDF de forma inteligente y responde preguntas basándose en su contenido o respondiendo de forma general, determinando dinámicamente la intención de la consulta mediante un LLM en Ollama.

## 📖 Documentación Detallada del Flujo y Módulos

He analizado todo el proyecto en profundidad y documentado de forma exhaustiva la arquitectura, el flujo de ejecución y cada uno de los módulos en el siguiente archivo:

👉 **[Explicación Detallada del Flujo del Proyecto (flujo_proyecto.md)](file:///C:/Users/osxar/Documents/Python/ragT/flujo_proyecto.md)**

En ese documento encontrarás:
- Diagramas de flujo en Mermaid (sincronización de documentos e intenciones RAG).
- Análisis profundo de cada módulo y submódulo.
- Configuración de las variables de entorno (`.env`).
- Resumen del ciclo de vida de la ejecución paso a paso.

## 🚀 Requisitos e Inicio Rápido

1. Asegúrate de tener configurado tu entorno virtual e instalar las dependencias con `uv` o `pip`.
2. Configura tu archivo `.env` local.
3. Coloca tus archivos PDF en la carpeta `input_docs` (se creará automáticamente al iniciar).
4. Ejecuta el sistema:
   ```bash
   python main.py
   ```
5. También puedes depurar y auditar la base vectorial local ejecutando:
   ```bash
   python temporal.py
   ```
