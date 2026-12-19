"""Lesson 1-4: the same question to a cloud model and a local one."""
import os
import time

import ollama
from dotenv import load_dotenv
from google import genai

load_dotenv()
CLOUD_MODEL = os.getenv("CLOUD_MODEL", "gemini-3.6-flash")
LOCAL_MODEL = os.getenv("LOCAL_MODEL", "gemma3")
QUESTION = "In one sentence: what is a sales quote?"

t = time.perf_counter()
client = genai.Client()  # reads GEMINI_API_KEY from the environment
cloud = client.models.generate_content(model=CLOUD_MODEL, contents=QUESTION)
print(f"Cloud ({time.perf_counter() - t:.1f} s):", cloud.text)

t = time.perf_counter()
local = ollama.chat(model=LOCAL_MODEL, messages=[{"role": "user", "content": QUESTION}])
print(f"Local ({time.perf_counter() - t:.1f} s):", local.message.content)
