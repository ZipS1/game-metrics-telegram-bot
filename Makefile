.PHONY: check-lint lint run

check-lint:
	poetry run ruff check
	poetry run pyprojectsort --check
	poetry check --lock --strict

lint:
	poetry run pyprojectsort
	poetry check

run:
	poetry run python main.py
