from dotenv import load_dotenv
import os
import gestionar_archivos
import procesar_documentos
import db_vectorial
import ollama_connection
import buscar_documentos
import gestionar_intension


load_dotenv()

#===== CONFIGURACIONES =====#
EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL")
DOCUMENTS_FOLDER = os.getenv("DOCUMENTS_FOLDER", "input_docs")
QDRANT_CLIENT_PATH = os.getenv("QDRANT_CLIENT_PATH", "qdrant_db")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "test_collection")
PROMPT_INSTRUCTIONS = os.getenv("NORMAL_PROMPT", "responde de forma corta y cordial a la siguiente pregunta ")
LLM_MODEL_NAME = os.getenv("LLM_MODEL")
CHUNK_SIZE = int(os.getenv("CHUNK_SIZE", 600))
CHUNK_OVERLAP = int(os.getenv("CHUNK_OVERLAP", 100))

client, vectorstore = None, None

#===== INICIO =====#
gestionar_archivos.inicializar_sistema(DOCUMENTS_FOLDER)
archivos = gestionar_archivos.detectar_cambios_en_archivos(DOCUMENTS_FOLDER)
print("QUEUE:", archivos)

#===== se ejecuta este bloque si hay cambios en los archivos dentro de la carpeta input_docs =====#
if archivos:
    for archivo in archivos:
        if archivo["estado"] == "insert":
            file_name = archivo["nombre"] + archivo["tipo"]
            pages = procesar_documentos.procesar_pdf(
                documents_folder=DOCUMENTS_FOLDER,
                file_name=file_name,
                strict_type="pdf"
            )

            chunk = procesar_documentos.divir_documento_en_chunks(
                pages, file_name, CHUNK_SIZE, CHUNK_OVERLAP
            )

            embedding = db_vectorial.definir_modelo_embeding(EMBEDDING_MODEL_NAME)

            [client, vectorstore] = db_vectorial.inicializar_db_vectorial(
                embedding,
                QDRANT_CLIENT_PATH,
                QDRANT_COLLECTION_NAME
            )

            db_vectorial.insertar_documentos_qdrant(vectorstore, chunk)

        if archivo["estado"] == "delete" and client:
            file_name = archivo["nombre"] + archivo["tipo"]
            db_vectorial.eliminar_documentos_qdrant(client, file_name, QDRANT_COLLECTION_NAME)


#===== NUEVO SISTEMA DE INTENCIONES RAG =====#
import json
import re

prompt = input("Ingrese su pregunta: ")

print("Detectando la intención del usuario...")
intent_resp = ollama_connection.intent(prompt)

intent = None
if intent_resp:
    try:
        intent_data = json.loads(intent_resp.strip())
        intent = intent_data.get("intent")
    except Exception:
        # Intento de extracción por regex por si el LLM devuelve formato extra
        match = re.search(r'\{\s*"intent"\s*:\s*"([^"]+)"\s*\}', intent_resp)
        if match:
            intent = match.group(1)
        else:
            # Búsqueda directa de palabras clave en el string devuelto
            for opt in ["comprobar_documentos_almacenados_antes_de_buscar", "buscar_documentos", "responder_sin_documentos"]:
                if opt in intent_resp:
                    intent = opt
                    break

if not intent:
    intent = "buscar_documentos"

print(f"Intención detectada: {intent}")

embedding = db_vectorial.definir_modelo_embeding(EMBEDDING_MODEL_NAME)

client, vectorstore = db_vectorial.inicializar_db_vectorial(
    embedding,
    QDRANT_CLIENT_PATH,
    QDRANT_COLLECTION_NAME
)

# Ejecución según la intención detectada
resultado = gestionar_intension.capturar_intension(intent, prompt, vectorstore)

if isinstance(resultado, list):
    if resultado:
        contexto = "\n\n".join(f"Documento: {doc.metadata.get('source', 'Desconocido')}\nContenido: {doc.page_content}" for doc in resultado)
        
        prompt_base = os.getenv("DOCUMENTS_PROMPT", "Responde la siguiente pregunta\n{user_ask}\nRespecto a los siguientes documentos\n{documents}")
        pregunta_formateada = prompt_base.replace("{user_ask}", prompt).replace("{documents}", contexto)
        
        print("Generando respuesta con Ollama basada en documentos...")
        response = ollama_connection.chat(pregunta_formateada, "")
        print("\nRespuesta:")
        print(response)
    else:
        print("\nNo se encontraron documentos relevantes para responder la pregunta.")
elif isinstance(resultado, str):
    print("\nRespuesta:")
    print(resultado)
else:
    print("\nNo se pudo obtener una respuesta para la intención detectada.")

if client:
    client.close()
