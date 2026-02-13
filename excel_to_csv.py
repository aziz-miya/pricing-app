import pandas as pd
import numpy as np

# -------------------------------------------------
# Config
# -------------------------------------------------
FILE_NAME = "stream_data.xlsx"
SHEET_NAME = "working_sheet"
OUTPUT_FILE = "stream_data.csv"

# -------------------------------------------------
# Load Excel
# -------------------------------------------------
df = pd.read_excel(FILE_NAME, sheet_name=SHEET_NAME)

# -------------------------------------------------
# Ensure expected columns exist
# -------------------------------------------------
expected_cols = [
    "ProductCode",
    "Category",
    "SubCategory",
    "ProductDescription",
    "ColorSearch",
    "DescriptionSearch",
    "CanSize",
    "PricePerCan",
    "EffectivePrice",
    "PricePerLitre",
    "Type",
    "Source"
]

for col in expected_cols:
    if col not in df.columns:
        df[col] = pd.NA

# -------------------------------------------------
# Clean text fields (INCLUDING ColorSearch)
# -------------------------------------------------
text_cols = [
    "ProductCode",
    "Category",
    "SubCategory",
    "ProductDescription",
    "DescriptionSearch",
    "Type",
    "Source",
    "ColorSearch"
]

for col in text_cols:
    df[col] = (
        df[col]
        .astype(str)
        .replace(["nan", "None", "NaN"], pd.NA)
        .str.upper()
        .str.strip()
    )

# -------------------------------------------------
# Numeric enforcement
# -------------------------------------------------
numeric_cols = [
    "CanSize",
    "PricePerCan",
    "EffectivePrice",
    "PricePerLitre"
]

for col in numeric_cols:
    df[col] = pd.to_numeric(df[col], errors="coerce")

# -------------------------------------------------
# Fill EffectivePrice if missing
# -------------------------------------------------
df["EffectivePrice"] = df["EffectivePrice"].fillna(df["PricePerCan"])

# -------------------------------------------------
# Safe PricePerLitre calculation
# -------------------------------------------------
df["PricePerLitre"] = np.where(
    df["PricePerLitre"].notna(),
    df["PricePerLitre"],
    np.where(
        (df["CanSize"] > 0) & (df["EffectivePrice"].notna()),
        df["EffectivePrice"] / df["CanSize"],
        pd.NA
    )
)

# -------------------------------------------------
# Data quality flag (DO NOT DROP ROWS)
# -------------------------------------------------
df["DataQualityFlag"] = np.where(
    df["PricePerLitre"].isna(),
    "PRICE_MISSING_OR_INVALID",
    "OK"
)

# -------------------------------------------------
# Final tidy-ups
# -------------------------------------------------
df["ColorSearch"] = df["ColorSearch"].fillna("NO_COLOR")

# -------------------------------------------------
# Export CSV
# -------------------------------------------------
df.to_csv(OUTPUT_FILE, index=False)

# -------------------------------------------------
# Debug info
# -------------------------------------------------
print("✅ stream_data.csv prepared successfully")
print(f"Rows exported: {len(df)}")
print("Unique colors:", sorted(df["ColorSearch"].unique()))
print("Data quality counts:")
print(df["DataQualityFlag"].value_counts())