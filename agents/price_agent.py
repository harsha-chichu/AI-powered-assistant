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



# # agents/price_agent.py
# import os
# import json
# import re
# import requests
# from dotenv import load_dotenv
# from langchain_groq import ChatGroq

# load_dotenv()  # Load .env

# GROQ_API_KEY = os.getenv("GROQ_API_KEY")
# SERPAPI_KEY = os.getenv("SERPAPI_KEY") 

# # Initialize LLM
# llm = ChatGroq(
#     model="llama-3.1-8b-instant",
#     api_key=GROQ_API_KEY,
#     temperature=0
# )


# def clean_json_output(content: str) -> str:
#     """Remove markdown fences and extract JSON block."""
#     content = re.sub(r"^```[a-zA-Z]*", "", content.strip())
#     content = re.sub(r"```$", "", content.strip())
#     match = re.search(r"\{.*\}", content, re.DOTALL)
#     return match.group(0) if match else content


# def get_serpapi_prices(product: dict, num_results: int = 5) -> dict:
#     """Fetch real-world prices using SerpAPI."""
#     if not SERPAPI_KEY:
#         return {"min": None, "max": None}

#     query = f"{product.get('brand')} {product.get('category')} second hand price"
#     url = "https://serpapi.com/search"
#     params = {"engine": "google", "q": query, "api_key": SERPAPI_KEY, "num": num_results}

#     try:
#         resp = requests.get(url, params=params, timeout=5).json()
#         prices = []
#         for item in resp.get("organic_results", []):
#             snippet = item.get("snippet", "")
#             matches = re.findall(r"₹\s?([\d,]+)", snippet)
#             for m in matches:
#                 prices.append(int(m.replace(",", "")))
#         if prices:
#             return {"min": min(prices), "max": max(prices)}
#     except Exception:
#         pass
#     return {"min": None, "max": None}

# def suggest_price(product: dict) -> dict:
#     """Suggest price range dynamically using age and condition; LLM only for reasoning."""
#     base = int(product.get("asking_price", 10000))
#     age_factor = max(0.3, 1 - product.get("age_months", 12)/120)
    
#     condition = product.get("condition", "").lower()
#     cond_factor = {"like new": 1.0, "good": 0.9}.get(condition, 0.8)
    
#     min_price = int(base * age_factor * cond_factor)
#     max_price = int(min_price * 1.15)

#     # Let LLM generate a short reasoning
#     prompt = f"""
#     You are a marketplace pricing assistant. 
#     Generate a **short, 6-12 word** reasoning why the price range 
#     ₹{min_price} - ₹{max_price} is suggested for:

#     Product: {product.get('brand')} {product.get('category')}, 
#     Condition: {product.get('condition')}, Age: {product.get('age_months')} months

#     ONLY RETURN the reasoning as a single sentence.
#     """
#     response = llm.invoke(prompt)
#     reasoning = response.content.strip().replace("\n", " ")
    
#     return {
#         "suggested_range": f"₹{min_price} - ₹{max_price}",
#         "reasoning": reasoning
#     }


# agents/price_agent.py
import os
import json
import re
import pandas as pd
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()  # Load .env

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# Initialize LLM for reasoning only
llm = ChatGroq(
    model="llama-3.1-8b-instant",
    api_key=GROQ_API_KEY,
    temperature=0
)

# Load dataset once at startup
DATA_PATH = os.path.join(os.path.dirname(__file__), "../data/products.csv")
try:
    dataset = pd.read_csv("../data/products.csv")
except FileNotFoundError:
    dataset = pd.DataFrame()


def clean_json_output(content: str) -> str:
    """Remove markdown fences and extract JSON block."""
    content = re.sub(r"^```[a-zA-Z]*", "", content.strip())
    content = re.sub(r"```$", "", content.strip())
    match = re.search(r"\{.*\}", content, re.DOTALL)
    if match:
        return match.group(0)
    return content


def get_dataset_prices(product: dict) -> dict:
    """Filter dataset for same category & brand."""
    if dataset.empty:
        return {}

    filtered = dataset[
        (dataset["category"].str.lower() == product.get("category", "").lower()) &
        (dataset["brand"].str.lower() == product.get("brand", "").lower())
    ]

    if filtered.empty:
        return {}

    return {
        "min": float(filtered["asking_price"].min()),
        "max": float(filtered["asking_price"].max()),
        "avg": float(filtered["asking_price"].mean()),
        "count": len(filtered)
    }


def calculate_fallback_price(product: dict) -> tuple:
    """Fallback price if dataset has no similar items, based on age & condition."""
    base = float(product.get("asking_price", 10000))
    age_months = product.get("age_months", 12)

    # Simple dynamic depreciation (without hardcoding exact percentages)
    # older items lose more value proportionally
    age_factor = max(0.3, 1 - (age_months / max(age_months, 120)))  # scale down with age

    condition = product.get("condition", "").lower()
    cond_factor = {"like new": 1.0, "good": 0.9}.get(condition, 0.8)

    min_price = int(base * age_factor * cond_factor)
    max_price = int(min_price * 1.15)
    return min_price, max_price


def suggest_price(product: dict) -> dict:
    """Hybrid price suggestion with concise, factual reasoning."""
    data_stats = get_dataset_prices(product)

    if data_stats:
        min_price = int(data_stats["min"])
        max_price = int(data_stats["max"])
    else:
        min_price, max_price = calculate_fallback_price(product)

    # Generate factual reasoning (rule-of-thumb style)
    prompt = f"""
    You are a marketplace pricing assistant.
    Generate a **short, factual, 1-line reasoning** explaining the suggested price range ₹{min_price} - ₹{max_price}.
    Use this style: "phones older than 24 months usually lose 30-40% of original value."
    
    Product details:
    - Category: {product.get('category')}
    - Brand: {product.get('brand')}
    - Condition: {product.get('condition')}
    - Age: {product.get('age_months')} months

    ONLY RETURN this one-line reasoning, no extra text.
    """

    try:
        response = llm.invoke(prompt)
        reasoning = response.content.strip().replace("\n", " ")
    except Exception:
        reasoning = f"{product.get('category')} older than {product.get('age_months')} months depreciates in value."

    return {
        "suggested_range": f"₹{min_price} - ₹{max_price}",
        "reasoning": reasoning
    }
