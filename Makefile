image:
	@docker build --build-arg COMMIT_SHA=$(git rev-parse --short HEAD) -t libreoffice-parser .

run:
	@docker run -d -p 8000:8000 -v /path/to/your/xlsx/files:/data --name excel-parser libreoffice-parser

