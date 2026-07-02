import os
import yaml
import procesar_documentos
from db_vectorial import db as vector_db

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

DOCUMENTS_FOLDER = config["paths"]["documents_folder"]
CHUNK_SIZE = config["chunks"]["size"]
CHUNK_OVERLAP = config["chunks"]["overlap"]

def inicializar_sistema():
    if not os.path.exists(DOCUMENTS_FOLDER):
        os.makedirs(DOCUMENTS_FOLDER)
        print(f"Carpeta '{DOCUMENTS_FOLDER}' creada.")

def insertar_archivos_nuevos():
    for nombre_archivo in os.listdir(DOCUMENTS_FOLDER):

        pages = procesar_documentos.procesar_pdf(
            documents_folder=DOCUMENTS_FOLDER,
            file_name=nombre_archivo,
        )

        content_hash = procesar_documentos.hash_contenido(pages)

        if vector_db.existe_documento(content_hash):
            print(f"  >> '{nombre_archivo}' ya existe, omitiendo.")
            continue

        chunks, doc_metadata = procesar_documentos.divir_documento_en_chunks(
            pages, nombre_archivo, CHUNK_SIZE, CHUNK_OVERLAP
        )

        vector_db.insertar_documentos(chunks, doc_metadata)  # ← ambos argumentos

def eliminar_documento(content_hash):
    vector_db.eliminar_documentos(content_hash)