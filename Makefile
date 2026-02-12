.PHONY: test test-local

test:
	docker compose run --rm test

test-local:
	pytest -q
