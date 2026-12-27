# AI Log Debugger

Легковесный плагин для Python, который перехватывает исключения через `loguru`, анализирует трейсбек с помощью LLM (через OpenAI-совместимый API / OpenRouter) и сохраняет структурированный отчёт с разбором и исправлением в JSON-файл.

## Возможности
- **Автоматический перехват ошибок:** интеграция с `loguru` через кастомный sink на уровне `ERROR`.
- **Tool-Calling:** если модели не хватает контекста из трейсбека, она сама запрашивает исходный код нужного `.py` файла через функцию `read_source_file`.
- **Структурированный вывод:** ответ возвращается строго в формате JSON (`cause`, `explanation`, `fixed_code`) с низкой температурой (`0.1`) для минимизации галлюцинаций.
- **Логирование отчётов:** каждый разбор автоматически сохраняется в файл вида `error_ГГГГ-ММ-ДД_ЧЧ-ММ.json`.

## Установка и запуск

1. Установите зависимости:
   ```bash
   pip install openai loguru python-dotenv
   ```

2. Создайте файл `.env` в корне проекта и укажите ваш API-ключ:
   ```env
   OPENROUTER_API_KEY=sk-or-v1-ваш_ключ
   ```

3. Подключите дебаггер в коде:
   ```python
   from loguru import logger
   from ai_debugger import setup_ai_debugger

   setup_ai_debugger()

   @logger.catch
   def divide(a, b):
       return a / b

   divide(10, 0)
   ```

## Пример выходного отчёта (`error_2026-12-28_00-21.json`)

```json
{
  "cause": "Деление на ноль (ZeroDivisionError) при передаче b=0.",
  "explanation": "В функции divide выполняется операция a / b без предварительной проверки делителя на ноль.",
  "fixed_code": "def divide(a, b):\n    if b == 0:\n        raise ValueError('Делитель не может быть равен нулю')\n    return a / b"
}
```
