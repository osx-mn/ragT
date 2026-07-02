from db_vectorial import db as vector_db
import gestionar_archivos
import ollama_connection
import gestionar_intension
import json
import yaml

#===== INICIO =====#

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

EMBEDDING_MODEL = config["models"]["embedding"]
QDRANT_CLIENT_PATH = config["paths"]["qdrant_client"]
QDRANT_COLLECTION_NAME = config["paths"]["qdrant_collection"]

gestionar_archivos.inicializar_sistema()
vector_db.definir_modelo_embedding(EMBEDDING_MODEL)
vector_db.inicializar(QDRANT_CLIENT_PATH, QDRANT_COLLECTION_NAME)
gestionar_archivos.insertar_archivos_nuevos()

#===== LOOP PRINCIPAL =====#
print("\nSistema RAG listo. Escribe 'salir' para terminar.\n")

while True:
    prompt = input("Tú: ").strip()

    if not prompt:
        continue

    if prompt.lower() == "salir":
        break

    intent_resp = ollama_connection.intent(prompt)
    intent = "responder_sin_documentos"

    if intent_resp:
        try:
            intent = json.loads(intent_resp.strip()).get("intent", "responder_sin_documentos")
        except json.JSONDecodeError:
            print("  >> No se pudo parsear la intención, usando fallback.")

    print(f"  >> Intención: {intent}")
    resultado = gestionar_intension.capturar_intension(intent, prompt, vector_db.vectorstore)
    print(resultado)

vector_db.close()
print("Sistema cerrado.")