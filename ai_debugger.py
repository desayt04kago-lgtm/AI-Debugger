import os
import json
from datetime import datetime
from openai import OpenAI
from loguru import logger
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.getenv("OPENROUTER_API_KEY", "")
client = OpenAI(base_url="https://openrouter.ai/api/v1", api_key=API_KEY)


def read_source_file(filepath: str) -> str:
    if not filepath.endswith(".py") or not os.path.exists(filepath):
        return "Файл не найден."
    with open(filepath, "r", encoding="utf-8") as f:
        return "".join(f.readlines()[:100])


TOOLS = [{
    "type": "function",
    "function": {
        "name": "read_source_file",
        "description": "Прочитать код .py файла из ошибки.",
        "parameters": {
            "type": "object",
            "properties": {"filepath": {"type": "string"}},
            "required": ["filepath"],
        },
    },
}]


def save_report(report: dict) -> str:
    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M")
    filename = f"error_{timestamp}.json"
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    return filename


def analyze_exception(tb_text: str) -> None:
    if not API_KEY:
        return

    messages = [
        {
            "role": "system",
            "content": (
                "Ты Python-разработчик. Разбери ошибку и ответь СТРОГО на русском языке. "
                "Если нужен код файла - вызови read_source_file. "
                "Верни ответ СТРОГО в формате JSON без лишнего текста: "
                '{"cause": "причина ошибки", "explanation": "краткий разбор", "fixed_code": "исправленный код"}'
            ),
        },
        {"role": "user", "content": tb_text},
    ]

    try:
        for _ in range(2):
            res = client.chat.completions.create(
                model="openrouter/free",
                messages=messages,
                tools=TOOLS,
                temperature=0.1,
            )
            msg = res.choices[0].message

            if msg.tool_calls:
                messages.append(msg)
                call = msg.tool_calls[0]
                args = json.loads(call.function.arguments or "{}")
                code = read_source_file(args.get("filepath", ""))
                messages.append({"role": "tool", "tool_call_id": call.id, "content": code})
                continue

            raw = (msg.content or "").strip().strip("`").removeprefix("json").strip()
            report = json.loads(raw)
            saved_file = save_report(report)

            print(
                f"\n--- AI Debug Report (сохранено в {saved_file}) ---\n"
                f"Причина: {report.get('cause')}\n"
                f"Разбор: {report.get('explanation')}\n"
                f"Фикс:\n{report.get('fixed_code')}\n"
                f"-------------------------------------------------\n"
            )
            return
    except Exception as e:
        print(f"[AI Debugger] Ошибка: {e}")


def _sink(message) -> None:
    if message.record["exception"]:
        analyze_exception(str(message))


def setup_ai_debugger() -> None:
    logger.add(_sink, level="ERROR")
