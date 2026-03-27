"""
edulearn_utils.py
-----------------
A utility module for the EduLearn Data Engineering Pipeline.
Contains helper functions for reading, validating, and summarising CSV data.

Author : [Your Full Name]
Batch  : Sigmoid Bengaluru 2026
Block  : 1
"""

import csv


# ─────────────────────────────────────────────
# FUNCTION 1 — read_csv
# ─────────────────────────────────────────────

def read_csv(filepath):
    """
    Read a CSV file and return its contents as a list of dictionaries.

    Each row in the CSV becomes one dictionary where the keys are the
    column headers and the values are the row values.

    Args:
        filepath (str): The full path to the CSV file.

    Returns:
        list[dict]: A list of row dictionaries. Empty list if file is empty.

    Raises:
        FileNotFoundError: Prints a clear error message if the file does not exist.
    """
    try:
        rows = []
        with open(filepath, newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                rows.append(dict(row))
        return rows

    except FileNotFoundError:
        print(f"[ERROR] File not found: '{filepath}'. Please check the path and try again.")
        return []


# ─────────────────────────────────────────────
# FUNCTION 2 — validate_not_null
# ─────────────────────────────────────────────

def validate_not_null(data, column):
    """
    Check whether any row has a missing (None or empty string) value
    in the given column.

    Args:
        data (list[dict]): The dataset returned by read_csv().
        column (str): The column name to check for null/empty values.

    Returns:
        dict: A result dictionary with three keys:
              - 'column'     : the column name that was checked
              - 'null_count' : number of rows where the value is missing
              - 'valid'      : True if no nulls found, False otherwise
    """
    null_count = 0
    for row in data:
        value = row.get(column)          # get() returns None if key is missing
        if value is None or str(value).strip() == '':
            null_count += 1

    return {
        'column'     : column,
        'null_count' : null_count,
        'valid'      : null_count == 0
    }


# ─────────────────────────────────────────────
# FUNCTION 3 — count_duplicates
# ─────────────────────────────────────────────

def count_duplicates(data, key_column):
    """
    Count how many rows have a duplicate value in the given key column.

    A value is a duplicate if it appears more than once. The first
    occurrence is considered original; every repeat is counted.

    Args:
        data (list[dict])  : The dataset returned by read_csv().
        key_column (str)   : The column whose values should be unique (e.g. 'enrollment_id').

    Returns:
        int: Number of duplicate rows found (0 means all values are unique).
    """
    seen   = set()
    dup_count = 0

    for row in data:
        value = row.get(key_column)
        if value in seen:
            dup_count += 1
        else:
            seen.add(value)

    return dup_count


# ─────────────────────────────────────────────
# FUNCTION 4 — log_summary
# ─────────────────────────────────────────────

def log_summary(table_name, row_count, null_report, dup_count):
    """
    Print a formatted one-line summary for a dataset.

    Args:
        table_name  (str)  : Name of the table/file (e.g. 'enrollments').
        row_count   (int)  : Total number of rows in the dataset.
        null_report (dict) : The dictionary returned by validate_not_null().
        dup_count   (int)  : The integer returned by count_duplicates().

    Returns:
        None: Prints to console only.

    Example output:
        [EduLearn] enrollments | rows: 503 | nulls in enrollment_id: 5 | duplicates: 7
    """
    column     = null_report['column']
    null_count = null_report['null_count']
    status     = "✅ CLEAN" if null_report['valid'] and dup_count == 0 else "⚠️  ISSUES FOUND"

    print(
        f"[EduLearn] {table_name:<20} | "
        f"rows: {row_count:<5} | "
        f"nulls in {column}: {null_count:<3} | "
        f"duplicates: {dup_count:<3} | "
        f"{status}"
    )


# ─────────────────────────────────────────────
# MAIN BLOCK — test all 4 functions
# ─────────────────────────────────────────────

if __name__ == "__main__":

    print("=" * 75)
    print("  EduLearn Data Quality Check — edulearn_utils.py")
    print("=" * 75)

    # ── Define each file and its primary key column ──────────────────────
    files_to_check = [
        ("customers",        "data/customers.csv",        "customer_id"),
        ("courses",          "data/courses.csv",           "course_id"),
        ("enrollments",      "data/enrollments.csv",       "enrollment_id"),
        ("enrollment_items", "data/enrollments_items.csv",  "item_id"),
        ("completions",      "data/completions.csv",       "completion_id"),
    ]

    for table_name, filepath, key_column in files_to_check:

        # Step 1 — read the file
        data = read_csv(filepath)

        if not data:
            print(f"[SKIP] {table_name} — could not be read.\n")
            continue

        # Step 2 — count rows
        row_count = len(data)

        # Step 3 — check nulls in the primary key column
        null_report = validate_not_null(data, key_column)

        # Step 4 — count duplicates in the primary key column
        dup_count = count_duplicates(data, key_column)

        # Step 5 — print the summary line
        log_summary(table_name, row_count, null_report, dup_count)

    print("=" * 75)
    print("  Check complete. Fix any ⚠️  issues before loading to Bronze.")
    print("=" * 75)