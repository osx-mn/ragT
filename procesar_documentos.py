import os
import hashlib
from datetime import datetime
from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

def procesar_pdf(documents_folder, file_name):
    file_path = f"{documents_folder}/{file_name}"
    reader = PdfReader(file_path)
    contenido = "\n".join([page.extract_text() or "" for page in reader.pages])
    return contenido

def hash_contenido(texto: str) -> str:
    return hashlib.sha256(texto.encode()).hexdigest()

def divir_documento_en_chunks(pages, file_name, chunk_size=600, chunk_overlap=100):
    nombre, extension = os.path.splitext(file_name)
    content_hash = hash_contenido(pages)

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )

    metadata = {
        "source": file_name,
        "nombre": nombre,
        "tipo": extension,
        "content_hash": content_hash,
        "fecha_insercion": datetime.now().isoformat(),
    }

    doc = Document(page_content=pages, metadata=metadata)
    chunks = text_splitter.split_documents([doc])

    for i, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = i
        chunk.metadata["chunk_total"] = len(chunks)

    # Metadata del documento completo para rag_documents
    doc_metadata = {**metadata, "chunk_total": len(chunks)}

    print(f"  >> Dividido en {len(chunks)} fragmentos")
    return chunks, doc_metadata  # ← ahora retorna ambos
