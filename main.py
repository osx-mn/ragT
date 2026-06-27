from dotenv import load_dotenv
from db_vectorial import db as vector_db
import os
import gestionar_archivos
from gestionar_archivos import db, Document
import ollama_connection
import gestionar_intension
import sincronizar_db


load_dotenv()

#===== CONFIGURACIONES =====#

EMBEDDING_MODEL_NAME = os.getenv("EMBEDDING_MODEL")
LLM_MODEL_NAME = os.getenv("LLM_MODEL")
QDRANT_CLIENT_PATH = os.getenv("QDRANT_CLIENT_PATH", "qdrant_db")
QDRANT_COLLECTION_NAME = os.getenv("QDRANT_COLLECTION_NAME", "test_collection")

#===== INICIO =====#
gestionar_archivos.inicializar_sistema()

# Detección manual de cambios
nuevos = gestionar_archivos.detectar_archivos_nuevos()
eliminados = gestionar_archivos.detectar_archivos_eliminados()
archivos = nuevos + eliminados
print("NUEVOS:", nuevos)
print("ELIMINADOS:", eliminados)

vector_db.inicializar(QDRANT_CLIENT_PATH, QDRANT_COLLECTION_NAME)

#===== se ejecuta este bloque si hay cambios en los archivos dentro de la carpeta input_docs =====#
if archivos:
    print("Sincronizando archivos con la base de datos vectorial...")
    sincronizar_db.sincronizar_archivos(archivos)

    for a in archivos:
        if a["estado"] == "insert":
            db.insert({"nombre": a["nombre"], "tipo": a["tipo"]})
        elif a["estado"] == "delete":
            db.remove((Document.nombre == a["nombre"]) & (Document.tipo == a["tipo"]))

#===== NUEVO SISTEMA DE INTENCIONES RAG =====#
import json

prompt = input("Ingrese su pregunta: ")

print("Detectando la intención del usuario...")
intent_resp = ollama_connection.intent(prompt)

print(f"\n\nRespuesta de Ollama para la intención: {intent_resp}\n\n")
intent = None
if intent_resp:
    intent_data = json.loads(intent_resp.strip())
    intent = intent_data.get("intent")

if not intent:
    print("No se pudo detectar la intención del usuario. Respondiendo sin documentos...")
    intent = "responder_sin_documentos"

print(f"Intención detectada: {intent}")

resultado = gestionar_intension.capturar_intension(intent, prompt, vector_db.vectorstore)
print(resultado)

vector_db.close()
