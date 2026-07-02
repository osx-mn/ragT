from langchain_ollama import ChatOllama
import yaml

with open("config.yaml", "r") as f:
    config = yaml.safe_load(f)

LLM_MODEL = config["models"]["llm"]

with open(config["prompts"]["intent"], "r") as f:
    PROMPT_INTENT = f.read()

with open(config["prompts"]["rewriting"], "r") as f:
    PROMPT_REWRITING = f.read()

llm = ChatOllama(model=LLM_MODEL, temperature=0)

def chat(ask, prompt_instruction):
    try:
        response = llm.invoke(prompt_instruction + ask)
        return response.content
    except Exception as e:
        print(f"Error de conexión con Ollama: {e}")
        return None
    
#========== WRAPPERS ==========#

def intent(ask):
    return chat(ask, PROMPT_INTENT)

def reescribir_query(ask):
    return chat(ask, PROMPT_REWRITING)