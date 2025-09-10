# # agents/price_agent.py
# from langchain_groq import ChatGroq
# import os
# from dotenv import load_dotenv
# import json

# load_dotenv()  # Load .env

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# # Initialize LLM
# llm = ChatGroq(
#     model="llama-3.1-8b-instant",
#     api_key=GROQ_API_KEY,
#     temperature=0
# )

# def suggest_price(product: dict) -> dict:
#     """
#     Returns a fair resale price range (with INR symbol) for a product.
#     Output: JSON: {"suggested_range": "₹min - ₹max", "reasoning": "..."}
#     """
#     prompt = f"""
#     You are a marketplace pricing expert. ONLY RETURN JSON. 
#     DO NOT ADD ANY EXPLANATIONS OR EXTRA TEXT OUTSIDE JSON.

#     Product details:
#     Category: {product.get('category')}
#     Brand: {product.get('brand')}
#     Condition: {product.get('condition')}
#     Age (months): {product.get('age_months')}
#     Asking Price: {product.get('asking_price')}

#     Output JSON format:
#     {{
#         "suggested_range": "₹min_price - ₹max_price",
#         "reasoning": "short explanation considering age, condition, and depreciation"
#     }}
#     """

#     response = llm.invoke(prompt)
#     content = response.content.strip()

#     # Remove accidental code blocks
#     if content.startswith("```"):
#         content = "\n".join(content.split("\n")[1:-1])

#     try:
#         return json.loads(content)
#     except json.JSONDecodeError:
#         # Fallback: wrap raw string if JSON fails
#         return {
#             "error": "Failed to parse Groq output",
#             "raw": content
#         }


# agents/price_agent.py
import os
import json
import re
import requests
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # Load .env

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SERPAPI_KEY = os.getenv("SERPAPI_KEY") 

# Initialize LLM
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0
)


def clean_json_output(content: str) -> str:
    """Remove markdown fences and extract JSON block."""
    content = re.sub(r"^```[a-zA-Z]*", "", content.strip())
    content = re.sub(r"```$", "", content.strip())
    match = re.search(r"\{.*\}", content, re.DOTALL)
    return match.group(0) if match else content


def get_serpapi_prices(product: dict, num_results: int = 5) -> dict:
    """Fetch real-world prices using SerpAPI."""
    if not SERPAPI_KEY:
        return {"min": None, "max": None}

    query = f"{product.get('brand')} {product.get('category')} second hand price"
    url = "https://serpapi.com/search"
    params = {"engine": "google", "q": query, "api_key": SERPAPI_KEY, "num": num_results}

    try:
        resp = requests.get(url, params=params, timeout=5).json()
        prices = []
        for item in resp.get("organic_results", []):
            snippet = item.get("snippet", "")
            matches = re.findall(r"₹\s?([\d,]+)", snippet)
            for m in matches:
                prices.append(int(m.replace(",", "")))
        if prices:
            return {"min": min(prices), "max": max(prices)}
    except Exception:
        pass
    return {"min": None, "max": None}

def suggest_price(product: dict) -> dict:
    """Suggest price range dynamically using SerpAPI, age & condition."""
    serp_prices = get_serpapi_prices(product)
    if serp_prices["min"] and serp_prices["max"]:
        min_price, max_price = serp_prices["min"], serp_prices["max"]
    else:
        # fallback to local calculation
        base = int(product.get("asking_price", 10000))
        age_factor = max(0.3, 1 - product.get("age_months", 12)/120)
        cond_factor = {"like new": 1.0, "good": 0.9}.get(product.get("condition", "").lower(), 0.8)
        min_price = int(base * age_factor * cond_factor)
        max_price = int(min_price * 1.15)

    # LLM reasoning
    prompt = f"""
    You are a marketplace pricing assistant. 
    Given the product below, ONLY RETURN a **short factual sentence (6-12 words)**
explaining why this price range is suggested. Use a practical rule-of-thumb style,
like: "Phones older than 24 months usually lose 30-35% of value."
    ₹{min_price} - ₹{max_price} is suggested for:

    Product: {product.get('brand')} {product.get('category')}, 
    Condition: {product.get('condition')}, Age: {product.get('age_months')} months

    ONLY RETURN the reasoning as a single sentence.
    """
    response = llm.invoke(prompt)
    reasoning = response.content.strip().replace("\n", " ")

    return {"suggested_range": f"₹{min_price} - ₹{max_price}", "reasoning": reasoning}
