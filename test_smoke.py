"""Manual smoke test for the four MCP tools against a real running Ollama.

Not a unit test suite (no mocking) - it requires Ollama to actually be
running locally with the configured model pulled. Run with:

    python test_smoke.py
"""
import sys

import server


SAMPLE_FUNCTION = """
def add(a, b):
    return a + b
"""


def check(name: str, result: str) -> bool:
    ok = isinstance(result, str) and len(result.strip()) > 0 and "не удалось подключиться" not in result
    status = "OK" if ok else "FAIL"
    print(f"[{status}] {name} -> {len(result)} chars")
    return ok


def main() -> int:
    results = [
        check("ask_ollama", server.ask_ollama("Скажи 'привет' в одном слове.")),
        check("ollama_explain_code", server.ollama_explain_code(SAMPLE_FUNCTION, language="python")),
        check("ollama_write_tests", server.ollama_write_tests(SAMPLE_FUNCTION, language="python")),
        check("ollama_add_comments", server.ollama_add_comments(SAMPLE_FUNCTION, language="python")),
    ]
    if all(results):
        print("PASS: all 4 tools returned responses from Ollama")
        return 0
    print("FAIL: one or more tools did not return a usable response")
    return 1


if __name__ == "__main__":
    sys.exit(main())
