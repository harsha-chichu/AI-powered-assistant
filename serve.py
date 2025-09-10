# serve.py
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Optional
from agents.price_agent import suggest_price
from agents.mod_agent import moderate_chat

app = FastAPI(title="Marketplace Agents API")

# ----------------------------
# Models
# ----------------------------
class Product(BaseModel):
    category: str
    brand: str
    condition: str
    age_months: int
    asking_price: float

class Message(BaseModel):
    text: str

# ----------------------------
# Routes
# ----------------------------
@app.post("/negotiate")
def negotiate(product: Product):
    """
    Suggest a fair resale price range with concise reasoning.
    """
    try:
        return suggest_price(product.dict())
    except Exception as e:
        print("Price suggestion error:", e)
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error during price suggestion."
        )

@app.post("/moderate")
def moderate(message: Message):
    """
    Moderates text and returns status + reason.
    """
    if not message.text:
        raise HTTPException(
            status_code=400,
            detail="Provide a 'text' field for moderation."
        )

    try:
        result = moderate_chat(message.text)
        return result
    except Exception as e:
        print("Moderation error:", e)
        raise HTTPException(
            status_code=500,
            detail="Internal Server Error during moderation."
        )
