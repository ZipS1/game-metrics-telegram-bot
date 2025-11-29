from src.api.setup import setup_application
from src.config.environment import load_environment


def main() -> None:
    load_environment()
    application = setup_application()
    application.run_polling()


if __name__ == "__main__":
    main()
