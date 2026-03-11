# profiler.py

import duckdb
import pandas as pd

# ===============================
# Column profiler
# ===============================

def profile_column(con, table, column):

    print(f"\n--- {table}.{column} ---")

    # basic stats
    stats_query = f"""
    SELECT
        COUNT(*) AS total_rows,
        COUNT({column}) AS non_null,
        COUNT(*) - COUNT({column}) AS nulls,
        approx_count_distinct({column}) AS unique_values
    FROM {table}
    """

    stats = con.execute(stats_query).fetchdf()
    print(stats)

    # top values
    try:
        top_query = f"""
        SELECT {column}, COUNT(*) AS count
        FROM {table}
        GROUP BY {column}
        ORDER BY count DESC
        LIMIT 10
        """

        top = con.execute(top_query).fetchdf()
        print("\nTop values:")
        print(top)

    except:
        print("Could not compute top values")

    # numeric stats (only works if numeric)
    try:
        numeric_query = f"""
        SELECT
            MIN({column}) AS min,
            MAX({column}) AS max,
            AVG({column}) AS avg,
            approx_quantile({column},0.5) AS median
        FROM {table}
        """

        numeric = con.execute(numeric_query).fetchdf()

        if numeric.notna().any(axis=None):
            print("\nNumeric stats:")
            print(numeric)

    except:
        pass


# ===============================
# Table profiler
# ===============================

def profile_table(con, table):

    print("\n===================================")
    print(f"Profiling table: {table}")
    print("===================================")

    schema = con.execute(f"PRAGMA table_info('{table}')").fetchdf()

    for col in schema["name"]:
        profile_column(con, table, col)


# ===============================
# Full database profiler
# ===============================

def profile_database(con):

    tables = con.execute("SHOW TABLES").fetchdf()["name"]

    for table in tables:
        profile_table(con, table)


# ===============================
# Run profiler
# ===============================

if __name__ == "__main__":

    DB_FILE = "db/ebird.duckdb"

    con = duckdb.connect(DB_FILE)

    profile_database(con)