from src.api.setup import setup_application
from src.config.environment import setup_environment


def main() -> None:
    setup_environment()
    application = setup_application()
    application.run_polling()


if __name__ == "__main__":
    main()
