from gestionar_archivos import db, Document
from ollama_connection import chat
from buscar_documentos import buscar_documentos, rerank
from dotenv import load_dotenv
import os

prompt_instructions= os.getenv("NORMAL_PROMPT")
documents_prompt= os.getenv("DOCUMENTS_PROMPT")

def comprobar_documentos_almacenados():
    docs = db.all()
    #imprimir lista de documentos almacenados
    if docs:
        print(f"Documentos almacenados ({len(docs)}):")
        for doc in docs:
            print(f"  - {doc['nombre']}{doc['tipo']}")
    else:
        print("No hay documentos almacenados.")
    return docs

def capturar_intension(intent, message, vectorstore=None):
    match intent:
        case "comprobar_documentos_almacenados_antes_de_buscar":
            comprobar_documentos_almacenados()

            if vectorstore is not None:
                prompt_sumary = chat("resumir pregunta para mejorar recuperación de documentos: "+message, documents_prompt)
                docs = buscar_documentos(prompt_sumary, vectorstore)
                print("Documentos recuperados de Qdrant (similitud coseno):")
                for doc in docs:
                    print(f"  - {doc.page_content[:80]}...")

                docs_reranked = rerank(message, docs, top_n=3)
                print("\nDocumentos reordenados por relevancia (CrossEncoder):")
                for doc in docs_reranked:
                    print(f"  - {doc.page_content[:80]}...")

                return docs_reranked

        case "buscar_documentos":
            prompt_sumary= chat("resumir pregunta para mejorar recuperación de documentos: "+message, documents_prompt)
            docs = buscar_documentos(prompt_sumary, vectorstore)
            print("Documentos recuperados de Qdrant (similitud coseno):")
            for doc in docs:
                print(f"  - {doc.page_content[:80]}...")

            docs_reranked = rerank(message, docs, top_n=3)
            print("\nDocumentos reordenados por relevancia (CrossEncoder):")
            for doc in docs_reranked:
                print(f"  - {doc.page_content[:80]}...")

            return docs_reranked
        case "responder_sin_documentos":
            return chat(message, prompt_instructions)
        case _:
            print(f"Intención no reconocida: {intent}")