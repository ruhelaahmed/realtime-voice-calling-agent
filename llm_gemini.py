# llm_gemini.py

import os
import google.generativeai as genai
from dotenv import load_dotenv
from prompt import instructions
from rag_api_client import query_rag_knowledge

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
genai.configure(api_key=GEMINI_API_KEY)

# Initialize Gemini model
model = genai.GenerativeModel("gemini-1.5-flash")  # or gemini-pro if needed

SYSTEM_PROMPT = instructions()

RAG_TRIGGER_KEYWORDS = [
    "services", "solutions", "what do you do", "how does your software work", "company info",
    "pricing", "tools", "your clients", "team", "experience", "support", "features", "faq",
    "who are you", "business", "your work", "background", "offering"
]

def should_use_rag(query: str) -> bool:
    return any(keyword in query.lower() for keyword in RAG_TRIGGER_KEYWORDS)

async def get_agent_response(user_text: str, customer_name: str = "") -> str:
    try:
        use_rag = should_use_rag(user_text)

        rag_data = ""
        if use_rag:
            rag_data = await query_rag_knowledge(user_text)

        # Build dynamic prompt
        base_prompt = SYSTEM_PROMPT.strip()

        if rag_data:
            base_prompt += f"\n\nHere is some internal knowledge to help you answer:\n{rag_data.strip()}"

        full_prompt = (
            f"{base_prompt}\n\nCustomer: {user_text}\n\n"
            f"Sarah (AI Agent):"
        )

        # Start chat session
        chat = model.start_chat(history=[])
        response = chat.send_message(full_prompt)

        return response.text.strip()

    except Exception as e:
        print(f"[Gemini Error] {e}")
        return "Sorry, I had trouble processing that. Could you please say it again?"

