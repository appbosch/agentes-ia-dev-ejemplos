"""Lesson 7-1: converts the lines of the Evaluation plan (the course's tool) into an ADK evalset.

Format of each line:  type | input | tools in order | expected result
Usage:  python -m module7.convert_plan plan.txt > module7/quotes.evalset.json
"""
import json
import re
import sys


def convert(lines: list[str], eval_set_id: str = "quotes_base") -> dict:
    cases = []
    for i, line in enumerate(l for l in lines if l.strip()):
        parts = [p.strip() for p in line.split("|")]
        if len(parts) < 4:
            continue
        kind, user_input, tools, expected = parts[:4]
        uses = [{"name": t.strip()} for t in tools.split(",") if t.strip() and t.strip().lower() != "none"]
        cases.append({
            "eval_id": f"{i + 1:02d}_{re.sub(r'[^a-z]', '', kind.lower())}",
            "conversation": [{
                "invocation_id": f"inv-{i + 1:02d}",
                "user_content": {"role": "user", "parts": [{"text": user_input}]},
                "final_response": {"role": "model", "parts": [{"text": expected}]},
                "intermediate_data": {"tool_uses": uses},
            }],
        })
    return {"eval_set_id": eval_set_id, "eval_cases": cases}


if __name__ == "__main__":
    print(json.dumps(convert(open(sys.argv[1], encoding="utf-8").read().splitlines()), ensure_ascii=False, indent=2))
