#!/bin/bash

# Start LibreOffice in the background with a socket listener
# This allows the Python parser to connect via UNO bridge
echo "Starting LibreOffice headless service on port 2002..."
soffice --headless --nologo --nofirststartwizard --accept="socket,host=0.0.0.0,port=2002;urp;" &

# Wait for LibreOffice to be ready
sleep 3

# Start the FastAPI service
echo "Starting FastAPI service on port 8000..."
exec python main.py
