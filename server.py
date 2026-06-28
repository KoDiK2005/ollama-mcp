"""MCP-сервер, проксирующий простые задачи в локальную модель через Ollama API.

Запускается по stdio и регистрирует инструменты, которые Claude Code может
вызывать вместо обращения к Claude API для тривиальных задач (объяснение
кода, тесты, комментарии), экономя токены.
"""
import os

import requests
from mcp.server.fastmcp import FastMCP

OLLAMA_HOST = os.environ.get("OLLAMA_HOST", "http://localhost:11434")
DEFAULT_MODEL = os.environ.get("OLLAMA_MODEL", "llama3")
REQUEST_TIMEOUT = int(os.environ.get("OLLAMA_TIMEOUT", "120"))

mcp = FastMCP("ollama-mcp")


def query_ollama(prompt: str, model: str | None = None) -> str:
    payload = {
        "model": model or DEFAULT_MODEL,
        "prompt": prompt,
        "stream": False,
    }
    try:
        resp = requests.post(
            f"{OLLAMA_HOST}/api/generate", json=payload, timeout=REQUEST_TIMEOUT
        )
        resp.raise_for_status()
    except requests.exceptions.ConnectionError:
        return (
            f"Ошибка: не удалось подключиться к Ollama на {OLLAMA_HOST}. "
            "Убедитесь, что Ollama запущена (команда `ollama serve`)."
        )
    except requests.exceptions.RequestException as exc:
        return f"Ошибка запроса к Ollama: {exc}"

    return resp.json().get("response", "").strip()


@mcp.tool()
def ask_ollama(prompt: str, model: str = "") -> str:
    """Отправить произвольный текстовый запрос в локальную модель Ollama и получить ответ.

    Используй для простых задач: объяснение кода, написание тестов,
    добавление комментариев, краткие пояснения, черновые формулировки —
    чтобы не тратить токены Claude API на то, что может сделать локальная модель.

    Args:
        prompt: Текст запроса для модели.
        model: Необязательное имя модели Ollama (по умолчанию берётся из
            переменной окружения OLLAMA_MODEL, иначе "llama3").
    """
    return query_ollama(prompt, model or None)


@mcp.tool()
def ollama_explain_code(code: str, language: str = "", model: str = "") -> str:
    """Объяснить переданный код простым языком через локальную модель Ollama.

    Используй для простых задач — объяснение кода — чтобы не тратить
    токены Claude API на пояснения, которые может дать локальная модель.

    Args:
        code: Фрагмент кода для объяснения.
        language: Необязательно — язык программирования (для контекста).
        model: Необязательное имя модели Ollama.
    """
    lang_hint = f" на языке {language}" if language else ""
    prompt = (
        f"Объясни простым языком, что делает следующий код{lang_hint}. "
        "Объяснение должно быть кратким и понятным новичку.\n\n"
        f"```\n{code}\n```"
    )
    return query_ollama(prompt, model or None)


@mcp.tool()
def ollama_write_tests(function_code: str, language: str = "python", model: str = "") -> str:
    """Написать базовые unit-тесты для переданной функции через локальную модель Ollama.

    Используй для простых задач — написание базовых тестов — чтобы не
    тратить токены Claude API на черновую генерацию тестов.

    Args:
        function_code: Код функции, для которой нужно написать тесты.
        language: Язык программирования (по умолчанию "python").
        model: Необязательное имя модели Ollama.
    """
    prompt = (
        f"Напиши базовые unit-тесты на языке {language} для следующей функции. "
        "Покрой основной сценарий, граничные случаи и хотя бы один случай ошибки. "
        "Выведи только код тестов.\n\n"
        f"```{language}\n{function_code}\n```"
    )
    return query_ollama(prompt, model or None)


@mcp.tool()
def ollama_add_comments(code: str, language: str = "", model: str = "") -> str:
    """Добавить поясняющие комментарии к переданному коду через локальную модель Ollama.

    Используй для простых задач — добавление комментариев — чтобы не
    тратить токены Claude API на механическую работу такого рода.

    Args:
        code: Код, к которому нужно добавить комментарии.
        language: Необязательно — язык программирования (для контекста).
        model: Необязательное имя модели Ollama.
    """
    lang_hint = f" на языке {language}" if language else ""
    prompt = (
        f"Добавь поясняющие комментарии к следующему коду{lang_hint}, "
        "не меняя сам код по смыслу. Верни полный код с комментариями.\n\n"
        f"```\n{code}\n```"
    )
    return query_ollama(prompt, model or None)


if __name__ == "__main__":
    mcp.run(transport="stdio")
