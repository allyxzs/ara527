# ARA 527 — Viagens
.PHONY: test demo grafico serve assets check clean

test:
	python3 -m unittest discover -s tests -v

demo:
	./bin/ara527 demo

grafico:
	./bin/ara527 grafico assets/grafico.svg

serve:
	./bin/ara527 serve

assets:
	python3 tools/make_assets.py

check: test
	./bin/ara527 grafico /tmp/grafico-527.svg
	diff assets/grafico.svg /tmp/grafico-527.svg

clean:
	find . -name __pycache__ -type d -exec rm -rf {} + 2>/dev/null || true
