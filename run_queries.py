# run_queries.py
import duckdb
import queries

# ===============================
# CONNECT TO DUCKDB
# ===============================
DB_FILE = 'db/ebird.duckdb' #'db/TEST_10_ebird.duckdb'
con = duckdb.connect(DB_FILE)

# ===============================
# QUERIES TO RUN
# ===============================
query_dict = {
    "Total checklists": queries.TOTAL_CHECKLISTS,
    "Total species": queries.TOTAL_SPECIES,
    "Total observations": queries.TOTAL_OBSERVATIONS,
    "Top 20 most observed species": queries.OBS_COUNT_PER_SPECIES,
    "Checklists with highest species diversity": queries.TOP_DIVERSITY_CHECKLISTS,
    "Average observation count per species (top 20)": queries.AVG_OBS_PER_SPECIES,
    "Checklist duration statistics (minutes)": queries.CHECKLIST_DURATION_STATS,
    "Checklist distance statistics (km)": queries.CHECKLIST_DISTANCE_STATS,
    "Observers per checklist": queries.OBSERVERS_STATS,
    "Species appearing in most checklists": queries.SPECIES_COVERAGE
}

# ===============================
# RUN AND PRINT RESULTS
# ===============================
for title, query in query_dict.items():
    print(f"\n=== {title} ===")
    df = queries.run_query(con, query)
    print(df)