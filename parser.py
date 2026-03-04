import uno
import os
import sys
import time
from com.sun.star.beans import PropertyValue
from com.sun.star.connection import NoConnectException

def get_uno_instance(host='localhost', port=2002):
    """Wait for LibreOffice to start and return the UNO context."""
    connection_str = f"socket,host={host},port={port};urp;StarOffice.ComponentContext"
    local_context = uno.getComponentContext()
    resolver = local_context.ServiceManager.createInstanceWithContext(
        "com.sun.star.bridge.UnoUrlResolver", local_context
    )
    
    # Try connecting multiple times
    for _ in range(10):
        try:
            return resolver.resolve(f"uno:{connection_str}")
        except NoConnectException:
            print(f"Waiting for LibreOffice on {host}:{port}...")
            time.sleep(1)
    
    raise Exception("Could not connect to LibreOffice. Is it running with --accept?")

def parse_xlsx(file_path, sheet_name, range_name=None, has_header=True, stop_at_empty=False):
    """
    Parse an XLSX file with optional range, header handling, and empty-row stopping.
    """
    if not os.path.isabs(file_path):
        file_path = os.path.abspath(file_path)
    
    file_url = uno.systemPathToFileUrl(file_path)
    
    context = get_uno_instance()
    smgr = context.ServiceManager
    desktop = smgr.createInstanceWithContext("com.sun.star.frame.Desktop", context)
    
    def make_prop(name, value):
        prop = PropertyValue()
        prop.Name = name
        prop.Value = value
        return prop

    props = (
        make_prop("Hidden", True),
        make_prop("ReadOnly", True),
    )
    
    document = desktop.loadComponentFromURL(file_url, "_blank", 0, props)
    
    try:
        document.calculateAll()
        
        sheets = document.getSheets()
        if not sheets.hasByName(sheet_name):
            raise Exception(f"Sheet '{sheet_name}' not found in {file_path}")
        
        sheet = sheets.getByName(sheet_name)
        
        if range_name:
            import re
            # Handle ranges like "A7:BH" or "A:B" by filling in missing row numbers
            match = re.match(r"^([A-Z]+)(\d*):([A-Z]+)(\d*)$", range_name, re.I)
            if match:
                col1, row1, col2, row2 = match.groups()
                
                # Find the actual end of the used area to fill missing row values
                cursor = sheet.createCursor()
                cursor.gotoEndOfUsedArea(False)
                last_used_row = cursor.getRangeAddress().EndRow + 1
                
                final_row1 = row1 if row1 else "1"
                final_row2 = row2 if row2 else str(last_used_row)
                
                clean_range = f"{col1}{final_row1}:{col2}{final_row2}"
                data_range = sheet.getCellRangeByName(clean_range)
            else:
                # Fallback to standard range or named range
                data_range = sheet.getCellRangeByName(range_name)
        else:
            # Get used range
            cursor = sheet.createCursor()
            cursor.gotoEndOfUsedArea(False)
            end_row = cursor.getRangeAddress().EndRow
            end_col = cursor.getRangeAddress().EndColumn
            data_range = sheet.getCellRangeByPosition(0, 0, end_col, end_row)
        
        # Extract data
        raw_data = data_range.getDataArray()
        
        processed_data = []
        for row in raw_data:
            # Check if row is empty (all cells are empty strings or None)
            is_empty = all(cell == "" or cell is None for cell in row)
            
            if stop_at_empty and is_empty:
                break
                
            processed_data.append(list(row))
            
        return processed_data
        
    finally:
        document.close(True)

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: python parser.py <file_path> <sheet_name>")
        sys.exit(1)
        
    file_path = sys.argv[1]
    sheet_name = sys.argv[2]
    
    try:
        result = parse_xlsx(file_path, sheet_name)
        for row in result:
            print(row)
    except Exception as e:
        print(f"Error: {e}")
        sys.exit(1)
