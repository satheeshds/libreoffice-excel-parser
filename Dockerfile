FROM python:3.11-slim-bookworm

ARG COMMIT_SHA=unknown

# Install LibreOffice and UNO dependencies
# python3-uno is crucial as it provides the bridge between Python and LibreOffice
RUN apt-get update && apt-get install -y --no-install-recommends \
    libreoffice-calc \
    libreoffice-script-provider-python \
    python3-uno \
    procps \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Set environment variables so the system python can find the UNO module in dist-packages
ENV PYTHONPATH="/usr/lib/python3/dist-packages"
ENV PYTHONUNBUFFERED=1

WORKDIR /app

# Install Python dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy application code
COPY . .

LABEL watchlog.project-repo="satheeshds/libreoffice-parser"
LABEL watchlog.commit-sha="${COMMIT_SHA}"
LABEL watchlog.monitor="true"
LABEL watchlog.service="libreoffice-parser"

# Ensure entrypoint is executable
COPY entrypoint.sh .
RUN chmod +x entrypoint.sh

EXPOSE 8000

CMD ["./entrypoint.sh"]
