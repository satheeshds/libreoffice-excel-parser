# LibreOffice XLSX Parser Service (Dockerized)

This service provides a FastAPI endpoint to parse specific sheets from `.xlsx` files using the LibreOffice API.

## Building and Running with Docker

### 1. Build the Image
```bash
docker build -t libreoffice-parser .
```

### 2. Run the Container
To parse files from your host machine, you should mount a directory (e.g., `/data`) to the container.

```bash
docker run -d -p 8000:8000 -v /path/to/your/xlsx/files:/data --name excel-parser libreoffice-parser
```

## API Usage

### Parse a Sheet

**Endpoint**: `GET /parse`

**Parameters**:
- `file_path` (string): Path to the file *inside the container*. If you mounted `/data`, use `/data/filename.xlsx`.
- `sheet_name` (string): The name of the sheet to extract.

**Example Request**:
```bash
curl "http://localhost:8000/parse?file_path=/data/test.xlsx&sheet_name=Sheet1"
```

## Project Structure
- `Dockerfile`: Sets up Debian + LibreOffice + Python 3.11 + PyUNO.
- `entrypoint.sh`: Starts the headless LibreOffice listener and the FastAPI app.
- `main.py`: FastAPI application wrapping the parser logic.
- `parser.py`: Implementation of the XLSX parsing using the UNO bridge.
- `requirements.txt`: Python package dependencies.
