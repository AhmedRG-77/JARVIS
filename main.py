
import sys

from core.router import JarvisRouter
from core.logger import get_logger


sys.stdout.reconfigure(encoding="utf-8")
sys.stdin.reconfigure(encoding="utf-8")


logger = get_logger("JARVIS")


def main():

    logger.info("J.A.R.V.I.S startup initiated.")

    print("=" * 45)
    print("          J.A.R.V.I.S ONLINE")
    print("=" * 45)
    print("Type 'exit' to shut down.\n")

    jarvis = None

    try:

        jarvis = JarvisRouter()

        logger.info("J.A.R.V.I.S is now online.")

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

    except Exception:

        logger.exception("Unexpected application error.")

        print("J.A.R.V.I.S encountered an unexpected error.")

    finally:

        if jarvis is not None:
            jarvis.close()

        logger.info("J.A.R.V.I.S shutdown completed.")


if __name__ == "__main__":
    main()
