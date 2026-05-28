from pypdf import PdfReader
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

def procesar_pdf(documents_folder, file_name, strict_type="pdf"):
    file_path = f"{documents_folder}/{file_name}"
    reader = PdfReader(file_path)
    contenido = "\n".join([page.extract_text() or "" for page in reader.pages])
    return contenido

def divir_documento_en_chunks(pages, file_name, chunk_size=600, chunk_overlap=100):
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap
    )
    doc = Document(page_content=pages, metadata={"source": file_name})
    chunks = text_splitter.split_documents([doc])
    print(f"  >> Dividido en {len(chunks)} fragmentos")
    return chunks
