import openpyxl, os

path = r"C:\Users\abcli\WorkBuddy\sci_cs_paper\CKWX\data\梦美.xlsx"
print("exists:", os.path.isfile(path))
wb = openpyxl.load_workbook(path, read_only=True, data_only=True)
print("SHEETS:", wb.sheetnames)
for ws in wb.worksheets:
    print("===", repr(ws.title), "max_row", ws.max_row, "max_col", ws.max_column)

# print first 60 rows of sheet2 (codebook) if exists
if len(wb.sheetnames) >= 2:
    ws = wb.worksheets[1]
    print("\n##### SHEET2 CODEBOOK (first 80 rows) #####")
    for i, row in enumerate(ws.iter_rows(values_only=True)):
        if i >= 80:
            break
        # compact print
        cells = [("" if c is None else str(c)) for c in row]
        line = " | ".join(cells).strip()
        if line:
            print(i, line)
