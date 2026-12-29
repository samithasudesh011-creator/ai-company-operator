"""Optional live check of the Manager's routing. Uses one Gemini call per case.

Run from backend: python -m app.evals
"""
import json
import time
from pathlib import Path

from app.agents import MANAGER, TRIAGE_SCHEMA, mask
from app.llm import LLMError, generate, model_name

CASES = json.loads((Path(__file__).resolve().parents[1] / "tests" / "golden.json")
                   .read_text(encoding="utf-8"))


def main():
    passed = 0
    for case in CASES:
        payload = {"subject": "Complaint", "message": mask(case["message"])}
        try:
            got = generate(MANAGER, json.dumps(payload), TRIAGE_SCHEMA)[0].get("route")
        except LLMError as e:
            got = f"error: {e}"
        ok = got == case["saved"]["route"]
        passed += ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['name']}: expected {case['saved']['route']}, got {got}")
        time.sleep(5)  # stay under free-tier rate limits
    print(f"Routing: {passed}/{len(CASES)} with {model_name()}")


if __name__ == "__main__":
    main()
