.PHONY: build test demo grafico serve assets check clean

build:
	./bin/ara705 --version

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara705 demo

grafico:
	./bin/ara705 grafico assets/grafico.svg

serve:
	./bin/ara705 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara705 grafico /tmp/ara705-grafico-check.svg
	diff assets/grafico.svg /tmp/ara705-grafico-check.svg
	./bin/ara705 demo > /dev/null

clean:
	find . -name __pycache__ -type d -exec rm -rf {} +
