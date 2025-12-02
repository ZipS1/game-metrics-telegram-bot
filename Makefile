.PHONY: check-lint lint test run

check-lint:
	poetry run ruff check
	poetry run pyprojectsort --check
	poetry check --lock --strict

lint:
	poetry run pyprojectsort
	poetry check

test:
	poetry run pytest

run:
	poetry run python main.py
