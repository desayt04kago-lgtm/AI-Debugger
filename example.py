from ai_debugger import setup_ai_debugger
from loguru import logger
setup_ai_debugger()



while True:
    try:
        n1 = int(input())
        n2 = int(input())
        print(n1 / n2)
    except Exception as e:
        logger.exception(e)
