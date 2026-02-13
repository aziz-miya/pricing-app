import pandas as pd

# -------------------------------------------
# CONFIG
# -------------------------------------------
FILE_NAME = "Converting to Excel Luxor price list Auto gold_2.xlsx"
SHEET_NAME = "Sheet1"   # <-- change to your sheet
OUTPUT_FILE = "unpivoted_output.xlsx"

# -------------------------------------------
# LOAD SHEET
# -------------------------------------------
df = pd.read_excel(FILE_NAME, sheet_name=SHEET_NAME)

# Clean column names
df.columns = [str(c).strip() for c in df.columns]

# -------------------------------------------
# IDENTIFY FIXED VS SIZE COLUMNS
# -------------------------------------------
id_cols = ["CODE", "COLOUR", "Column4"]

size_cols = [c for c in df.columns if c not in id_cols]

# -------------------------------------------
# UNPIVOT (MELT)
# -------------------------------------------
long_df = df.melt(
    id_vars=id_cols,
    value_vars=size_cols,
    var_name="CanSize",
    value_name="price"
)

# -------------------------------------------
# CLEAN DATA
# -------------------------------------------
# Drop empty prices
long_df["price"] = pd.to_numeric(long_df["price"], errors="coerce")
long_df = long_df.dropna(subset=["price"])

# Normalize CanSize (convert headers to numbers)
def parse_size(size):
    s = str(size).upper()
    if "500" in s:
        return 0.5
    if "1" in s:
        return 1
    if "5" in s:
        return 5
    if "25" in s:
        return 25
    if "200" in s:
        return 200
    return None

long_df["CanSize"] = long_df["CanSize"].apply(parse_size)

# Drop rows where size couldn't be determined
long_df = long_df.dropna(subset=["CanSize"])

# -------------------------------------------
# EXPORT
# -------------------------------------------
long_df.to_excel(OUTPUT_FILE, index=False)

print("Unpivot complete →", OUTPUT_FILE)
