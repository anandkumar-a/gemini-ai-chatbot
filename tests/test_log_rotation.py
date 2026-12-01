
import logging
import os

from logging.handlers import RotatingFileHandler


def main():

    os.makedirs("logs", exist_ok=True)

    test_file = "logs/rotation_test.log"

    logger = logging.getLogger("rotation_test")
    logger.setLevel(logging.INFO)
    logger.propagate = False

    handler = RotatingFileHandler(
        test_file,
        maxBytes=1024,
        backupCount=2,
        encoding="utf-8"
    )

    logger.addHandler(handler)

    # Generate enough messages to trigger rotation
    for number in range(100):
        logger.info(
            "Test log message %s: %s",
            number,
            "A" * 100
        )

    handler.flush()
    handler.close()
    logger.removeHandler(handler)

    # Check whether rotation occurred
    backup_file = test_file + ".1"

    if os.path.exists(backup_file):
        print("SUCCESS: Log rotation is working.")
    else:
        raise AssertionError("Log rotation did not occur.")

    # Clean up temporary test files
    for suffix in ("", ".1", ".2"):
        path = test_file + suffix

        if os.path.exists(path):
            os.remove(path)

    print("Temporary test files cleaned up.")


if __name__ == "__main__":
    main()
