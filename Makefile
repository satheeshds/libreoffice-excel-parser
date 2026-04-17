DATA_DIR ?=

.PHONY: image run 

image:
	@docker build --build-arg COMMIT_SHA=$(shell git rev-parse --short HEAD) -t libreoffice-parser .

run:
	@if [ -z "$(DATA_DIR)" ]; then \
		echo "DATA_DIR is required. Usage: make run DATA_DIR=/absolute/path/to/xlsx/files"; \
		exit 1; \
	fi
	@docker run -d -p 8000:8000 -v $(DATA_DIR):/data --name excel-parser libreoffice-parser

