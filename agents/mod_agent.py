# agents/mod_agent.py
import os
import json
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()

# Load API key
GROQ_API_KEY = os.getenv("GROQ_API_KEY")
if not GROQ_API_KEY:
    raise ValueError("GROQ_API_KEY not found in environment variables")

# Initialize Groq client
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0
)

def parse_llm_output(content: str) -> dict:
    """Parse LLM output and safely extract JSON, even if wrapped in code fences."""
    content = re.sub(r"^```|```$", "", content.strip())
    match = re.search(r"\{.*\}", content, re.DOTALL)
    if match:
        try:
            return json.loads(match.group(0))
        except json.JSONDecodeError:
            return {"status": "Safe", "reason": "Failed to parse JSON"}
    return {"status": "Safe", "reason": content[:100] or "No response"}

def moderate_chat(message: str) -> dict:
    """Moderates a chat message using Groq."""
    prompt = f"""
    You are a content moderation AI.
    Classify this chat message into one of:
    ["Abusive", "Spam", "Personal Info", "Safe"]

    Rules:
    - "Personal Info" = phone numbers, emails, or sensitive info
    - "Abusive" = insulting/offensive language
    - "Spam" = ads, scams, repetitive promotions
    - "Safe" = no issues

    ONLY RETURN JSON in this format:
    {{
        "status": "chosen_category",
        "reason": "short explanation"
    }}

    Message: "{message}"
    """

    try:
        response = llm.invoke(prompt)
        content = response.content if hasattr(response, "content") else str(response)
        return parse_llm_output(content)
    except Exception as e:
        return {"status": "Safe", "reason": f"Error during moderation: {str(e)}"}