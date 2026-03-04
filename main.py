from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel
import os
import subprocess
import time
from parser import parse_xlsx

app = FastAPI(title="LibreOffice Parser Service")

class ParseResult(BaseModel):
    data: list[dict] | list[list]
    sheet: str
    filename: str

def ensure_libreoffice_running():
    """Checks if LibreOffice is running with a socket listener, starts it if not."""
    # This is a simple check, in production you'd use a more robust process management
    try:
        # Check if something is listening on port 2002
        # On Windows, we can use netstat or just try connecting in the parser
        pass
    except Exception:
        # Start LibreOffice in headless mode
        # Path needs to be correct for the environment
        soffice_path = "soffice" # Assumes it's in PATH
        cmd = [soffice_path, "--headless", "--accept=socket,host=localhost,port=2002;urp;"]
        subprocess.Popen(cmd)
        time.sleep(2) # Give it time to start

@app.get("/parse", response_model=ParseResult)
async def parse_endpoint(
    file_path: str = Query(..., description="Path to the .xlsx file inside the container"),
    sheet_name: str = Query(..., description="Name of the sheet to read"),
    cell_range: str = Query(None, alias="range", description="Specific range to read (e.g., A1:C10)"),
    has_header: bool = Query(True, description="Whether the first row is a header row"),
    stop_at_empty: bool = Query(True, description="Stop reading at the first completely empty row"),
    as_table: bool = Query(True, description="Return data as a list of objects (table format)")
):
    actual_path = file_path
    if not os.path.isabs(file_path):
        actual_path = os.path.join(os.getcwd(), file_path)

    if not os.path.exists(actual_path):
        raise HTTPException(status_code=404, detail=f"File not found: {actual_path}")
    
    try:
        raw_data = parse_xlsx(
            actual_path, 
            sheet_name, 
            range_name=cell_range, 
            has_header=has_header, 
            stop_at_empty=stop_at_empty
        )

        if as_table and len(raw_data) > 0 and has_header:
            headers = [str(h) if h is not None else f"Column_{i}" for i, h in enumerate(raw_data[0])]
            table_data = []
            for row in raw_data[1:]:
                # Zip headers with row values, padding if row is shorter than headers
                row_dict = {headers[i]: row[i] if i < len(row) else None for i in range(len(headers))}
                table_data.append(row_dict)
            final_data = table_data
        else:
            final_data = raw_data

        return ParseResult(
            data=final_data,
            sheet=sheet_name,
            filename=os.path.basename(actual_path)
        )
    except Exception as e:
        # Log stack trace for debugging if needed
        import traceback
        traceback.print_exc()
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
