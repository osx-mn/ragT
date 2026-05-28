from langchain_ollama import ChatOllama
from dotenv import load_dotenv
import os

load_dotenv()

PROMPT_INTENT= os.getenv("INTENT")
LLM_MODEL = os.getenv("LLM_MODEL")

#===== CHAT =====#
def chat(ask, prompt_instruction):
    llm = ChatOllama(
        model=LLM_MODEL,
        temperature=0
    )

    try:
        response= llm.invoke(prompt_instruction+ask)
        return response.content
    except Exception as e:
        print(f"Error de conección con Ollama: {e}")
        return None

def intent(ask):
    llm = ChatOllama(
        model=LLM_MODEL,
        temperature=0
    )

    try:
        response= llm.invoke(PROMPT_INTENT+ask)
        return response.content
    except Exception as e:
        print(f"Error de conección con Ollama: {e}")
        return None