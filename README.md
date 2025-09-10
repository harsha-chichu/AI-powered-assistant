# AI-Powered Assistant for Marketplace (Intern Project Assessment)

## 📌 Overview
This project is an **AI-powered assistant for a second-hand marketplace**, designed to help buyers and sellers with two core tasks:

1. **Price Suggestion** – Estimate a fair market price range for a product based on category, brand, condition, age, and online pricing references.  
2. **Chat Moderation** – Detect whether a buyer–seller message is safe, abusive, spammy, or contains personal information (e.g., phone numbers).

The agents are implemented as **modular Python functions**, enhanced by **Groq’s LLaMA-3.1 model** for reasoning, integrated with **SerpAPI** for live market prices, and backed by a dataset of real sample marketplace items.  
This ensures **realistic outputs**, **short factual reasoning**, and **practical utility** in real-world marketplaces.

---

## 🧩 Agents

### 1. Price Suggestor Agent (`agents/price_agent.py`)
- **Input:** Product details (dict or JSON).
- **Logic:**  
  1. Tries to fetch real-world price range using **SerpAPI (Google Search)**.  
  2. Falls back to local dataset (`data/products.csv`) if online prices are unavailable.  
  3. If no dataset match, applies **age × condition depreciation formula**.  
  4. Generates **short, factual reasoning** (rule-of-thumb style, e.g., "Phones older than 24 months usually lose around 30-35% of its original value").
- **Output (JSON) Example:**
```json
{
  "suggested_range": "₹22050 - ₹25357",
  "reasoning": "Phones older than 30 months typically retain 60-70% of their original value."
}
```

---

### 2. Chat Moderation Agent (`agents/mod_agent.py`)
- **Input:** A message string.
- **Logic:**  
  - Uses rules + Groq LLM to classify as `Safe`, `Abusive`, `Spam`, or `Personal Info`.  
  - Detects phone numbers/emails with regex for reliability.  
- **Output (JSON) Example:**
```json
{
  "status": "Abusive",
  "reason": "Insulting language used"
}
```

---

## 🚀 Setup & Usage

### 1. Clone Repo
```bash
git clone https://github.com/harsha-chichu/AI-powered-assistant.git
cd AI-powered-assistant
```

### 2. Create Virtual Environment
```bash
python -m venv .venv
source .venv/bin/activate   # Linux/Mac
.venv\Scripts\activate      # Windows
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure Environment
Create a `.env` file in the project root:
```
GROQ_API_KEY=your_groq_api_key_here
SERPAPI_KEY=your_serpapi_key_here
```

### 5. Run Agents in Python
```python
from agents.price_agent import suggest_price
from agents.mod_agent import moderate_chat

# Example product for price suggestion
product = {
    "category": "Mobile",
    "brand": "Samsung",
    "condition": "Good",
    "age_months": 36,
    "asking_price": 35000
}
print(suggest_price(product))
# -> {
#     "suggested_range": "₹22050 - ₹25357",
#     "reasoning": "Phones older than 30 months typically retain 60-70% of their original value."
# }

# Example message for moderation
message = {"text": "hey idiot"}
print(moderate_chat(message["text"]))
# -> {
#     "status": "Abusive",
#     "reason": "Insulting language used"
# }
```

---

## 🌐 API Endpoints (Optional Bonus)
You can expose agents via **FastAPI**:

- `POST /negotiate` → Price Suggestor  
- `POST /moderate` → Chat Moderation  

Start server:
```bash
uvicorn serve:app --reload
```

### Price Suggestor Example
- **POST** `http://127.0.0.1:8000/negotiate`
- **Body:**
```json
{
  "category": "Mobile",
  "brand": "Samsung",
  "condition": "Good",
  "age_months": 36,
  "asking_price": 35000
}
```

**Response:**
```json
{
    "suggested_range": "₹22050 - ₹25357",
    "reasoning": "Phones older than 30 months typically retain 60-70% of their original value."
}
```

### Chat Moderation Example
- **POST** `http://127.0.0.1:8000/moderate`
- **Body:**
```json
{
    "text": "hey idiot"
}
```

**Response:**
```json
{
    "status": "Abusive",
    "reason": "Insulting language used"
}
```

---

## 📊 Dataset
Located at `data/products.csv`.  
Contains **15 real-world-style items** (mobiles, laptops, furniture, fashion, etc.) with fields:
```
id, title, category, brand, condition, age_months, asking_price, location
```

---

## ✅ Evaluation Criteria Coverage

- **Agent Implementation:**  
  Agents are structured as independent, reusable modules (`suggest_price`, `moderate_chat`), now including **online price fetching**.  

- **Correctness:**  
  Price ranges combine live SerpAPI results + dataset + depreciation. Moderation reliably detects spam, abuse, and personal info.  

- **Code Quality:**  
  Clear modular functions, docstrings, `.env` config, dataset separated in `data/`, agents in `agents/`.  

- **Practicality:**  
  Pricing, reasoning, and moderation are useful in real-world marketplaces.  

- **Creativity (Bonus):**  
  - Hybrid price logic (online + dataset + fallback).  
  - LLM-driven human-style reasoning with short, factual statements.  
  - Regex-based personal info detection.  
  - Optional FastAPI endpoints for deployment.  

---

## 🛠️ Future Improvements
- Fraud detection for unrealistic prices.  
- Multi-agent negotiation (buyer vs seller suggested ranges).  
- Expanded dataset and category-specific pricing rules.  
- Offline fallback LLM for environments without API keys.  

---

## 👤 Author
Harsha Vardhan  
AI Intern Project – Marketplace Agents  
Submission: **10/09/2025**
