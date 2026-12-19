"""Lesson 2-1: a single call; the model proposes, you decide."""
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from module2.tools import search_product

load_dotenv()
client = genai.Client()
config = types.GenerateContentConfig(
    tools=[search_product],
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)
request = " ".join(sys.argv[1:]) or "I need 50 two-inch ball valves"
r = client.models.generate_content(model=os.getenv("CLOUD_MODEL", "gemini-3.6-flash"), contents=request, config=config)
for call in r.function_calls or []:
    print(call.id, call.name, call.args)
if not r.function_calls:
    print("No calls:", r.text)
