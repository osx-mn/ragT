from langchain_huggingface import HuggingFaceEmbeddings
from langchain_qdrant import QdrantVectorStore
from qdrant_client import QdrantClient, models
import uuid

DOCUMENTS_COLLECTION= "rag_documents"

class VectorDatabase:
    def __init__(self):
        self.client = None
        self.vectorstore = None
        self.embedding = None
        self.collection_name = None

    def definir_modelo_embedding(self, nombre_modelo):
        print(f"Definiendo modelo de embedding: {nombre_modelo}")
        self.embedding = HuggingFaceEmbeddings(model_name=nombre_modelo)

    def conectar_cliente(self, ruta):
        if self.client is not None:
            print("Cliente ya conectado.")
            return

        self.client = QdrantClient(path=ruta)
        print("Cliente Qdrant conectado.")

    def crear_coleccion_chunks(self, nombre_coleccion):
        if self.client is None:
            raise ValueError("Debes llamar a conectar() primero")
        if self.embedding is None:
            raise ValueError("Debes llamar a definir_modelo_embedding() primero")

        if not self.client.collection_exists(nombre_coleccion):
            vector_size = len(self.embedding.embed_query("test"))
            self.client.create_collection(
                collection_name=nombre_coleccion,
                vectors_config=models.VectorParams(
                    size=vector_size,
                    distance=models.Distance.COSINE,
                ),
            )
            print(f"Colección '{nombre_coleccion}' creada.")
        else:
            print(f"Colección '{nombre_coleccion}' ya existe.")

        self.collection_name = nombre_coleccion

    def crear_coleccion_documentos(self):
        if not self.client.collection_exists(DOCUMENTS_COLLECTION):
            self.client.create_collection(
                collection_name=DOCUMENTS_COLLECTION,
                vectors_config={},  # sin vectores
            )
            print(f"Colección '{DOCUMENTS_COLLECTION}' creada.")
        else:
            print(f"Colección '{DOCUMENTS_COLLECTION}' ya existe.")

    def inicializar_vectorstore(self, nombre_coleccion):
        if self.client is None:
            raise ValueError("Debes llamar a conectar() primero")
        if self.embedding is None:
            raise ValueError("Debes llamar a definir_modelo_embedding() primero")

        self.vectorstore = QdrantVectorStore(
            client=self.client,
            collection_name=nombre_coleccion,
            embedding=self.embedding,
        )
        print("VectorStore inicializado.")
    
    def existe_documento(self, content_hash: str) -> bool:
        resultados, _ = self.client.scroll(
            collection_name=DOCUMENTS_COLLECTION,
            scroll_filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="content_hash",
                        match=models.MatchValue(value=content_hash),
                    )
                ]
            ),
            limit=1,
            with_payload=False,
            with_vectors=False,
        )
        return len(resultados) > 0

    #========= Funciones públicas ==========

    def insertar_documentos(self, documents, doc_metadata: dict):
        self.vectorstore.add_documents(documents)

        doc_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, doc_metadata["content_hash"]))

        self.client.upsert(
            collection_name=DOCUMENTS_COLLECTION,
            points=[
                models.PointStruct(
                    id=doc_id,
                    vector={},
                    payload=doc_metadata,
                )
            ]
        )
        print(f"  >> '{doc_metadata.get('source')}' insertado en chunks y registrado en índice.")

    def eliminar_documentos(self, content_hash):
        # rag_chunks → langchain guarda la metadata bajo "metadata.content_hash"
        filtro_chunks = models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="metadata.content_hash",
                        match=models.MatchValue(value=content_hash),
                    )
                ]
            )
        )

        # rag_documents → guardado directamente en el payload como "content_hash"
        filtro_docs = models.FilterSelector(
            filter=models.Filter(
                must=[
                    models.FieldCondition(
                        key="content_hash",
                        match=models.MatchValue(value=content_hash),
                    )
                ]
            )
        )
        self.client.delete(collection_name=self.collection_name, points_selector=filtro_chunks)
        self.client.delete(collection_name=DOCUMENTS_COLLECTION, points_selector=filtro_docs)
        print("Documento eliminado de ambas colecciones.")

    def listar_documentos(self):
        documentos = []
        next_offset = None

        while True:
            records, next_offset = self.client.scroll(
                collection_name=DOCUMENTS_COLLECTION,
                limit=100,
                offset=next_offset,
                with_payload=True,
                with_vectors=False,
            )

            for record in records:
                documentos.append(record.payload)

            if next_offset is None:
                break

        return documentos
    
    def inicializar(self, ruta_qdrant, nombre_coleccion):
        self.conectar_cliente(ruta_qdrant)
        self.crear_coleccion_chunks(nombre_coleccion)
        self.crear_coleccion_documentos()
        self.inicializar_vectorstore(nombre_coleccion)
        return self.client, self.vectorstore

    def close(self):
        if self.client:
            self.client.close()

db = VectorDatabase()