import pandas as pd

# Read Excel
df = pd.read_excel("stream_data.xlsx", sheet_name="working_sheet")

# Write CSV
df.to_csv("stream_data.csv", index=False)

print("Excel converted to CSV successfully.")