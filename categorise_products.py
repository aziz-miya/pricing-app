from openpyxl import load_workbook
import re
import csv

# ------------------------------------------------------------
# Config
# ------------------------------------------------------------
FILE_NAME = "stream_data.xlsx"
SHEET_NAME = "working_sheet"
OUTPUT_CSV = "stream_data.csv"

CATEGORY_RULES_CSV = "list_categorise.csv"
SUBCATEGORY_RULES_CSV = "list_subs.csv"
COLOR_RULES_CSV = "list_colors.csv"

CATEGORY_COL = 2
SUBCATEGORY_COL = 3
DESC_COL = 4
COLOR_COL = 5
START_ROW = 2

DELIMITER = "|"   # Used to join multiple matches

# ------------------------------------------------------------
def normalise(text):
    if text is None:
        return ""
    return re.sub(r"\s+", " ", str(text).upper().strip())

# ------------------------------------------------------------
def load_rules(csv_file):
    rules = []
    with open(csv_file, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames)
        value_col, keyword_col = headers[0], headers[1]

        for row in reader:
            rules.append({
                "value": row[value_col].strip(),
                "keyword": normalise(row[keyword_col])
            })
    return rules

# ------------------------------------------------------------
def classify_multiple(description, rules):
    d = normalise(description)

    if not d:
        return None

    matches = []

    for rule in rules:
        kw = rule["keyword"]

        # Make space/hyphen tolerant
        pattern = re.sub(r"\s+", r"[-\\s]?", kw)

        # Word boundary + optional plural
        if re.search(rf"\b{pattern}S?\b", d):
            if rule["value"] not in matches:
                matches.append(rule["value"])

    if matches:
        return DELIMITER.join(matches)

    return None

# ------------------------------------------------------------
def main():
    wb = load_workbook(FILE_NAME, data_only=True)
    ws = wb[SHEET_NAME]

    headers = [cell.value for cell in ws[1]]
    rows_out = []

    # Load rule sets once
    category_rules = load_rules(CATEGORY_RULES_CSV)
    subcategory_rules = load_rules(SUBCATEGORY_RULES_CSV)
    color_rules = load_rules(COLOR_RULES_CSV)

    for row in range(START_ROW, ws.max_row + 1):
        row_values = [
            ws.cell(row=row, column=col).value
            for col in range(1, ws.max_column + 1)
        ]

        desc = ws.cell(row=row, column=DESC_COL).value

        category = classify_multiple(desc, category_rules)
        subcategory = classify_multiple(desc, subcategory_rules)
        color = classify_multiple(desc, color_rules)

        if category:
            row_values[CATEGORY_COL - 1] = category
        if subcategory:
            row_values[SUBCATEGORY_COL - 1] = subcategory
        if color:
            row_values[COLOR_COL - 1] = color

        rows_out.append(row_values)

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows_out)

    print("✅ CSV rebuilt with MULTI-value Category, SubCategory & ColorSearch.")

# ------------------------------------------------------------
if __name__ == "__main__":
    main()