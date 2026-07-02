from sentence_transformers import CrossEncoder
import ollama_connection
import yaml

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

#========== INICIALIZACIÓN DE MODELOS ==========#

RERANKER_MODEL_NAME = config["models"]["reranker"]
RETRIEVER_K = config["retrieval"]["k"]
RERANKER_TOP_N = config["retrieval"]["reranker_top_n"]

cross_encoder = CrossEncoder(RERANKER_MODEL_NAME)

#===== DEFINICIÓN DE PADDING TOKEN =====#
if cross_encoder.tokenizer.pad_token is None:
    if cross_encoder.tokenizer.eos_token is not None:
        cross_encoder.tokenizer.pad_token = cross_encoder.tokenizer.eos_token
    else:
        cross_encoder.tokenizer.add_special_tokens({'pad_token': '[PAD]'})
    cross_encoder.model.resize_token_embeddings(len(cross_encoder.tokenizer))

cross_encoder.model.config.pad_token_id = cross_encoder.tokenizer.pad_token_id
cross_encoder.tokenizer.padding_side = "right"


#===== FUNCIONES  =====#

def reescribir_query(prompt: str) -> str:
    query_limpia = ollama_connection.reescribir_query(prompt)
    if query_limpia is None:
        print("  >> Rewriting falló, usando prompt original.")
        return prompt
    print(f"  >> Query reescrita: {query_limpia}")
    return query_limpia

def buscar_documentos(prompt, vectorstore, re_ranking=False):
    retriever = vectorstore.as_retriever(
        search_type="similarity",
        search_kwargs={"k": RETRIEVER_K}
    )
    retrieve_documents = retriever.invoke(prompt)
    return retrieve_documents

def rerank(query, documents, top_n=RERANKER_TOP_N):
    pairs = [(query, doc.page_content) for doc in documents]
    scores = cross_encoder.predict(pairs, batch_size=len(pairs))
    
    ordered_scores = sorted(zip(scores, documents), key=lambda x: x[0], reverse=True)
    
    # for score, doc in ordered_scores[:RERANKER_TOP_N]:
    #     print("Score: ", score)
    #     print(doc.page_content)
    #     print("\n-----------------------------------------------------------\n")

    return [doc for score, doc in ordered_scores[:RERANKER_TOP_N]]
