
from app.config.logging_config import setup_logging


def main():

    logger = setup_logging()

    logger.debug("This is a debug message.")

    logger.info("Chatbot application started.")

    logger.warning("Gemini API retry attempted.")

    logger.error("Gemini request failed.")

    logger.critical("Critical application error.")

    print("\nLogging test completed.")
    print("Check logs/app.log for recorded messages.")


if __name__ == "__main__":
    main()
