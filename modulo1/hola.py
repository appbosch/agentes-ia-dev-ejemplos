"""Lección 1-4: la misma pregunta a un modelo en la nube y a uno local."""
import os
import time

import ollama
from dotenv import load_dotenv
from google import genai

load_dotenv()
MODELO_NUBE = os.getenv("MODELO_NUBE", "gemini-3.6-flash")
MODELO_LOCAL = os.getenv("MODELO_LOCAL", "gemma3")
PREGUNTA = "En una frase: ¿qué es una cotización?"

t = time.perf_counter()
cliente = genai.Client()  # lee GEMINI_API_KEY del entorno
nube = cliente.models.generate_content(model=MODELO_NUBE, contents=PREGUNTA)
print(f"Nube ({time.perf_counter() - t:.1f} s):", nube.text)

t = time.perf_counter()
local = ollama.chat(model=MODELO_LOCAL, messages=[{"role": "user", "content": PREGUNTA}])
print(f"Local ({time.perf_counter() - t:.1f} s):", local.message.content)
