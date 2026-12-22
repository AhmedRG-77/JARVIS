
import sys

from core.errors import MissingApiKeyError
from core.router import JarvisRouter
from core.logger import get_logger


sys.stdout.reconfigure(encoding="utf-8")
sys.stdin.reconfigure(encoding="utf-8")


logger = get_logger("JARVIS")


def main():

    logger.info("J.A.R.V.I.S startup initiated.")

    jarvis = None

    try:

        jarvis = JarvisRouter()

        logger.info("J.A.R.V.I.S is now online.")

        print("=" * 45)
        print("          J.A.R.V.I.S ONLINE")
        print("=" * 45)
        print("Type 'exit' to shut down.\n")

        while True:

            command = input("You: ").strip()

            if command.lower() in {"exit", "quit"}:

                logger.info("Shutdown command received.")

                print("J.A.R.V.I.S: Goodbye.")
                break

            if not command:
                continue

            response = jarvis.process(command)

            print("\nJ.A.R.V.I.S:", response, "\n")

    except KeyboardInterrupt:

        logger.warning("J.A.R.V.I.S interrupted by user.")

        print("\nJ.A.R.V.I.S: Goodbye.")

    except MissingApiKeyError:

        logger.error("Gemini API key is missing.")

        print("مفتاح Gemini غير موجود. أضف GEMINI_API_KEY في ملف .env.")
        print("Gemini API key is missing. Add GEMINI_API_KEY to the .env file.")

    except Exception:

        logger.exception("Unexpected application error.")

        print("J.A.R.V.I.S encountered an unexpected error.")

    finally:

        if jarvis is not None:
            jarvis.close()

        logger.info("J.A.R.V.I.S shutdown completed.")


if __name__ == "__main__":
    main()
