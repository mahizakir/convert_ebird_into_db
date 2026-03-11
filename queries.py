# queries.py
# ===============================
# DuckDB eBird analytical queries
# ===============================

# --- Utility to run queries ---
def run_query(con, query):
    return con.execute(query).fetchdf()


# --- Basic counts ---
TOTAL_CHECKLISTS = "SELECT COUNT(*) AS total_checklists FROM checklists;"
TOTAL_SPECIES = "SELECT COUNT(*) AS total_species FROM species;"
TOTAL_OBSERVATIONS = "SELECT COUNT(*) AS total_observations FROM observations;"


# --- Top observed species ---
OBS_COUNT_PER_SPECIES = """
SELECT s.common_name, COUNT(*) AS obs_count
FROM observations o
JOIN species s ON o.species_id = s.species_id
GROUP BY s.common_name
ORDER BY obs_count DESC
LIMIT 20;
"""


# --- Checklists with highest species diversity ---
TOP_DIVERSITY_CHECKLISTS = """
SELECT o.sampling_event_id, COUNT(DISTINCT o.species_id) AS species_count
FROM observations o
GROUP BY o.sampling_event_id
ORDER BY species_count DESC
LIMIT 20;
"""


# --- Average observation count per species ---
AVG_OBS_PER_SPECIES = """
SELECT 
    s.common_name,
    AVG(CAST(NULLIF(o.observation_count,'X') AS DOUBLE)) AS avg_count
FROM observations o
JOIN species s ON o.species_id = s.species_id
GROUP BY s.common_name
ORDER BY avg_count DESC
LIMIT 20;
"""


# --- Checklists duration statistics ---
CHECKLIST_DURATION_STATS = """
SELECT 
    MIN(duration_minutes) AS min_duration,
    MAX(duration_minutes) AS max_duration,
    AVG(duration_minutes) AS avg_duration,
    approx_quantile(duration_minutes, 0.5) AS median_duration,
    approx_quantile(duration_minutes, 0.25) AS q1_duration,
    approx_quantile(duration_minutes, 0.75) AS q3_duration
FROM checklists;
"""


# --- Distance statistics ---
CHECKLIST_DISTANCE_STATS = """
SELECT 
    MIN(effort_distance_km) AS min_distance,
    MAX(effort_distance_km) AS max_distance,
    AVG(effort_distance_km) AS avg_distance,
    approx_quantile(effort_distance_km, 0.5) AS median_distance
FROM checklists;
"""


# --- Number of observers per checklist ---
OBSERVERS_STATS = """
SELECT 
    MIN(number_observers) AS min_observers,
    MAX(number_observers) AS max_observers,
    AVG(number_observers) AS avg_observers,
    approx_quantile(number_observers, 0.5) AS median_observers
FROM checklists;
"""


# --- Species with most checklists ---
SPECIES_COVERAGE = """
SELECT s.common_name, COUNT(DISTINCT o.sampling_event_id) AS checklist_count
FROM observations o
JOIN species s ON o.species_id = s.species_id
GROUP BY s.common_name
ORDER BY checklist_count DESC
LIMIT 20;
"""