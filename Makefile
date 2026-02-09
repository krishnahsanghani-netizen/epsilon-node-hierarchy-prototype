.PHONY: test run bench api docker-build

test:
	PYTHONPATH=src python3 -m unittest discover -s tests -q

run:
	PYTHONPATH=src python3 -m node_hierarchy.cli --input examples/sample_input.txt --source-type text --out outputs --title "Cell Signaling"

bench:
	PYTHONPATH=src python3 tools/run_benchmarks.py

api:
	PYTHONPATH=src python3 -m node_hierarchy.serve

docker-build:
	docker build -t node-hierarchy-prototype .
