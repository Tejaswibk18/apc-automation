from src.core.automation import AFCAutomation
from src.utils.logger import Logger


def main():

    logger = Logger.setup()

    automation = AFCAutomation(logger)

    automation.run()


if __name__ == "__main__":
    main()