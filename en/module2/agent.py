"""Lesson 2-2: the agent's complete loop, by hand."""
import os
import sys

from dotenv import load_dotenv
from google import genai
from google.genai import types

from module2.tools import TOOLS

load_dotenv()
MODEL = os.getenv("CLOUD_MODEL", "gemini-3.6-flash")
MAX_STEPS = int(os.getenv("MAX_STEPS", "8"))
INSTRUCTIONS = """You are the quotes assistant of an industrial distributor in Guadalajara.
1. Identify the products and quantities the customer asks for.
2. Use search_product and check_stock for each one.
3. If the customer gives their RFC, use customer_price; never make up prices.
4. If you can't find a product or there's no stock, say so clearly.
5. Answer with a table of line items: SKU, quantity, stock and price if you have it."""

client = genai.Client()
config = types.GenerateContentConfig(
    system_instruction=INSTRUCTIONS,
    tools=list(TOOLS.values()),
    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
)


def run(request: str, verbose: bool = True) -> str:
    contents = [types.Content(role="user", parts=[types.Part(text=request)])]
    for step in range(MAX_STEPS):
        r = client.models.generate_content(model=MODEL, contents=contents, config=config)
        if not r.function_calls:
            return r.text
        contents.append(r.candidates[0].content)  # keep the full content
        parts = []
        for call in r.function_calls:
            function = TOOLS.get(call.name)
            try:
                result = function(**(call.args or {})) if function else {"error": "Tool not allowed"}
            except Exception as e:  # the error goes back to the model
                result = {"error": str(e)}
            if verbose:
                print(f"[step {step + 1}] {call.name}({call.args}) -> {result}")
            parts.append(types.Part(function_response=types.FunctionResponse(
                id=call.id, name=call.name, response={"result": result})))
        contents.append(types.Content(role="user", parts=parts))
    raise RuntimeError("Step limit reached: hand over to a person")


if __name__ == "__main__":
    print(run(" ".join(sys.argv[1:]) or "50 VAL-200 valves and 20 two-inch elbows for RFC ABA010101AA1"))
