# rag_api_client.py

import requests
import os
from dotenv import load_dotenv

load_dotenv()

RAG_API_URL = os.getenv("RAG_API_URL")  # e.g. "http://localhost:8000/query"

def query_rag_knowledge(query: str) -> str:
    try:
        response = requests.post(RAG_API_URL, json={"query": query})
        if response.status_code == 200:
            return response.json().get("response", "Sorry, I couldn't find an answer.")
        else:
            return "Sorry, something went wrong with the RAG system."
    except Exception as e:
        return f"Error contacting RAG API: {str(e)}"
