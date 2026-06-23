import os
from typing import Union
from langchain_openai import ChatOpenAI
from langchain_ollama import ChatOllama
from dotenv import load_dotenv

load_dotenv()

def get_model(agent_type: str = "default"):
    """
    Optimized Model Routing Engine for MacBook Air.
    Routes agents to fast, small-parameter models to ensure <1s response times.
    """
    use_local = os.getenv("USE_LOCAL_LLM", "true").lower() == "true"
    
    # Model Mapping Map
    MODEL_MAP = {
        "supervisor": os.getenv("SUPERVISOR_MODEL", "qwen2.5:3b"),
        "planner": os.getenv("PLANNER_MODEL", "qwen2.5:3b"),
        "critic": os.getenv("CRITIC_MODEL", "qwen2.5:3b"),
        "research": os.getenv("RESEARCH_MODEL", "phi4-mini"),
        "retrieval": os.getenv("RETRIEVAL_MODEL", "phi4-mini"),
        "default": os.getenv("LOCAL_MODEL", "qwen2.5:3b")
    }

    if use_local:
        model_name = MODEL_MAP.get(agent_type, MODEL_MAP["default"])
        print(f"--- ROUTING [LOCAL]: {agent_type} -> {model_name} (Ollama) ---")
        return ChatOllama(
            model=model_name, 
            temperature=0,
            num_predict=256 # Massive optimization: prevents rambling
        )
    
    # API Fallback (Standard OpenAI)
    return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o"), temperature=0)
