from ollama_connection import chat
from rag import buscar_documentos, rerank, reescribir_query
import yaml

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

with open(config["prompts"]["normal"], "r") as f:
    NORMAL_PROMPT = f.read()

with open(config["prompts"]["documents"], "r") as f:
    DOCUMENTS_PROMPT = f.read()

#===== FUNCIONES INTERNAS =====# 

def _responder_con_documentos(docs, message):
    if not docs:
        return "\nNo se encontraron documentos relevantes para responder la pregunta."

    contexto = "\n\n".join(
        f"Documento: {doc.metadata.get('source', 'Desconocido')}\nContenido: {doc.page_content}"
        for doc in docs
    )

    pregunta_formateada = DOCUMENTS_PROMPT.replace("{user_ask}", message).replace("{documents}", contexto)
    response = chat(pregunta_formateada, "")
    return f"\nRespuesta:\n{response}" if response else "\nNo se pudo generar una respuesta."

def _buscar_documentos(message, vectorstore, rewriting=True, reranking=True):
    if vectorstore is None:
        return "\nNo hay vectorstore disponible para buscar documentos."

    query = reescribir_query(message) if rewriting else message
    docs = buscar_documentos(query, vectorstore)

    if reranking:
        docs = rerank(query, docs)

    return _responder_con_documentos(docs, message)

def _responder_sin_documentos(message):
    response = chat(message, NORMAL_PROMPT)
    return f"\nRespuesta:\n{response}" if response else "\nNo se pudo generar una respuesta."

#===== DISPATCHER =====# 

def capturar_intension(intent, message, vectorstore=None, rewriting=True, reranking=True):
    match intent:
        case "buscar_documentos":
            return _buscar_documentos(message, vectorstore, rewriting, reranking)
        case "responder_sin_documentos":
            return _responder_sin_documentos(message)
        case _:
            return f"\nIntención no reconocida: {intent}"