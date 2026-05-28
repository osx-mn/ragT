from sentence_transformers import CrossEncoder
from tinydb import TinyDB
from dotenv import load_dotenv
import os

load_dotenv()

#===== CONFIGURACIONES =====#

db = TinyDB("documents_process.json")

RERANKER_MODEL_NAME= os.getenv("RERANKER_MODEL")
cross_encoder= CrossEncoder(RERANKER_MODEL_NAME)

#===== DEFINICIÓN DE PADDING TOKEN =====#
if cross_encoder.tokenizer.pad_token is None:
    if cross_encoder.tokenizer.eos_token is not None:
        cross_encoder.tokenizer.pad_token = cross_encoder.tokenizer.eos_token
    else:
        cross_encoder.tokenizer.add_special_tokens({'pad_token': '[PAD]'})
    cross_encoder.model.resize_token_embeddings(len(cross_encoder.tokenizer))

cross_encoder.model.config.pad_token_id = cross_encoder.tokenizer.pad_token_id
cross_encoder.tokenizer.padding_side = "right"

def buscar_documentos(prompt, vectorstore, re_ranking=False):
    #Resumir la pregunta del usuario para mejorar la recuperación de documentos
    
    retriever= vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": 3}
    )
    retrieve_documents= retriever.invoke(prompt)

    return retrieve_documents

def comprobar_documentos_almacenados():
    documents= db.all()
    list_docs= [doc["nombre"] for doc in documents]
    return list_docs

def rerank(query, documents, top_n=3):
    pairs= [(query, doc.page_content) for doc in documents]
    scores= cross_encoder.predict(pairs, batch_size=len(pairs))
    
    ordered_scores= sorted(zip(scores, documents), key=lambda x: x[0], reverse=True)
    
    for score, doc in ordered_scores[:top_n]:
        print("Score: ", score)
        print(doc.page_content)
        print("\n-----------------------------------------------------------\n")

    return [doc for score, doc in ordered_scores[:top_n]]