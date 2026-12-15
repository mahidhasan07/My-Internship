"""FastAPI service for the Sonali Bank virtual assistant (prototype).

Run:  uvicorn main:app --port 8000
The PHP website (Controller/ChatController.php) calls POST /chat.
"""
import time

from fastapi import FastAPI
from pydantic import BaseModel, Field

import chatbot
import db

db.init_db()
app = FastAPI(title="Sonali Bank Virtual Assistant (Prototype)", version="1.0")


class Message(BaseModel):
    message: str = Field(..., max_length=500)


@app.get("/health")
def health():
    return {"status": "ok", "intents": sorted(chatbot.INTENTS.keys()), "threshold": chatbot.THRESHOLD}


@app.post("/chat")
def chat(m: Message):
    started = time.perf_counter()
    result = chatbot.reply(m.message)
    result["latency_ms"] = round((time.perf_counter() - started) * 1000, 1)
    return result
