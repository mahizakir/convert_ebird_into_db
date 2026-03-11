import duckdb
import pandas as pd

# ===============================
# PARAMETERS
# ===============================
DB_FILE = 'db/ebird.duckdb'

# Full dataset
SAMPLING_FILE = 'data/sampling_rel/ebd_sampling_relJan-2026.txt.gz'  # 33 cols
OBS_FILE = 'data/rel/ebd_relJan-2026.txt.gz'  # 52 cols

CHUNK_SIZE = 500_000  # adjust based on RAM

# Optional small test files
# SMALL_FILE_OBS = 'data/rel/test_small_rel.txt'
# SMALL_FILE_SAMPLING = 'data/sampling_rel/test_small_sampling.txt'

# Uncomment these lines for test run
# OBS_FILE = SMALL_FILE_OBS
# SAMPLING_FILE = SMALL_FILE_SAMPLING

# ===============================
# CONNECT TO DUCKDB
# ===============================
con = duckdb.connect(DB_FILE)

# ===============================
# STEP 1: Create checklists table
# ===============================
print("Creating checklists table...")
con.execute("""
CREATE TABLE IF NOT EXISTS checklists (
    sampling_event_id TEXT PRIMARY KEY,
    observer_id TEXT,
    country TEXT,
    country_code TEXT,
    state TEXT,
    state_code TEXT,
    county TEXT,
    county_code TEXT,
    iba_code TEXT,
    bcr_code FLOAT,
    usfws_code TEXT,
    atlas_block TEXT,
    locality TEXT,
    locality_id TEXT,
    locality_type TEXT,
    latitude FLOAT,
    longitude FLOAT,
    observation_date TEXT,
    time_observations_started TEXT,
    observation_type TEXT,
    protocol_name TEXT,
    protocol_code TEXT,
    project_names TEXT,
    project_identifiers TEXT,
    duration_minutes FLOAT,
    effort_distance_km FLOAT,
    effort_area_ha FLOAT,
    number_observers FLOAT,
    all_species_reported INT,
    group_identifier TEXT,
    checklist_comments TEXT,
    last_edited_date TEXT
)
""")

# ===============================
# STEP 2: Stream checklists in chunks
# ===============================
print("Streaming sampling file in chunks...")

chk_cols = [
    "SAMPLING EVENT IDENTIFIER","OBSERVER ID","COUNTRY","COUNTRY CODE","STATE",
    "STATE CODE","COUNTY","COUNTY CODE","IBA CODE","BCR CODE","USFWS CODE",
    "ATLAS BLOCK","LOCALITY","LOCALITY ID","LOCALITY TYPE","LATITUDE",
    "LONGITUDE","OBSERVATION DATE","TIME OBSERVATIONS STARTED","OBSERVATION TYPE",
    "PROTOCOL NAME","PROTOCOL CODE","PROJECT NAMES","PROJECT IDENTIFIERS",
    "DURATION MINUTES","EFFORT DISTANCE KM","EFFORT AREA HA","NUMBER OBSERVERS",
    "ALL SPECIES REPORTED","GROUP IDENTIFIER","CHECKLIST COMMENTS","LAST EDITED DATE"
]

numeric_cols_chk = [
    'BCR CODE','LATITUDE','LONGITUDE','DURATION MINUTES','EFFORT DISTANCE KM',
    'EFFORT AREA HA','NUMBER OBSERVERS','ALL SPECIES REPORTED'
]

with pd.read_csv(
    SAMPLING_FILE,
    sep='\t',
    compression='gzip',
    chunksize=CHUNK_SIZE,
    dtype=str,
    low_memory=False,
    keep_default_na=False
) as reader:
    for i, chunk in enumerate(reader):
        # if i >= 15:  # stop after first 15 chunks
        #     print("Reached 15 chunks, moving on...")
        #     break
        print(f"Processing checklist chunk {i+1} ({len(chunk)} rows)...")
        
        # convert numeric columns safely
        for col in numeric_cols_chk:
            chunk[col] = pd.to_numeric(chunk[col], errors='coerce')

        # ensure PROJECT IDENTIFIERS is string
        chunk['PROJECT IDENTIFIERS'] = chunk['PROJECT IDENTIFIERS'].astype(str)

        # register and insert
        con.register("tmp_chunk", chunk[chk_cols])
        con.execute("INSERT INTO checklists SELECT * FROM tmp_chunk")
        con.unregister("tmp_chunk")

print("Checklists loaded ✅")

# ===============================
# STEP 3: Create species table
# ===============================
print("Creating species table...")
con.execute("""
CREATE TABLE IF NOT EXISTS species (
    species_id TEXT PRIMARY KEY,
    common_name TEXT,
    scientific_name TEXT,
    taxonomic_order BIGINT,
    category TEXT,
    subspecies_common_name TEXT,
    subspecies_scientific_name TEXT,
    exotic_code TEXT
)
""")

# ===============================
# STEP 4: Create observations table
# ===============================
print("Creating observations table...")
con.execute("""
CREATE TABLE IF NOT EXISTS observations (
    sampling_event_id TEXT,
    species_id TEXT,
    global_unique_id TEXT,
    observation_count TEXT,
    breeding_code TEXT,
    breeding_category TEXT,
    behavior_code TEXT,
    age_sex TEXT,
    approved INT,
    reviewed INT,
    has_media INT,
    species_comments TEXT
)
""")

# ===============================
# STEP 5: Stream observations in chunks
# ===============================
print("Processing observations in chunks...")

species_cols = [
    'TAXON CONCEPT ID','COMMON NAME','SCIENTIFIC NAME','TAXONOMIC ORDER','CATEGORY',
    'SUBSPECIES COMMON NAME','SUBSPECIES SCIENTIFIC NAME','EXOTIC CODE'
]

obs_cols = [
    'SAMPLING EVENT IDENTIFIER','TAXON CONCEPT ID','GLOBAL UNIQUE IDENTIFIER','OBSERVATION COUNT',
    'BREEDING CODE','BREEDING CATEGORY','BEHAVIOR CODE','AGE/SEX',
    'APPROVED','REVIEWED','HAS MEDIA','SPECIES COMMENTS'
]

with pd.read_csv(
    OBS_FILE,
    sep='\t',
    compression='gzip',
    chunksize=CHUNK_SIZE,
    dtype=str,
    low_memory=False,
    keep_default_na=False
) as reader:
    for i, chunk in enumerate(reader):
        # if i >= 15:  # stop after first 15 chunks
        #     print("Reached 15 chunks, moving on...")
        #     break
        print(f"Processing observation chunk {i+1} ({len(chunk)} rows)...")

        # --- Species ---
        species_chunk = chunk[species_cols].drop_duplicates()
        con.register("tmp_species", species_chunk)
        con.execute("""
        INSERT INTO species
        SELECT * FROM tmp_species
        ON CONFLICT (species_id) DO NOTHING
        """)
        con.unregister("tmp_species")

        # --- Observations ---
        obs_chunk = chunk[obs_cols]
        con.register("tmp_obs", obs_chunk)
        con.execute("INSERT INTO observations SELECT * FROM tmp_obs")
        con.unregister("tmp_obs")

print("All chunks processed ✅")

# ===============================
# STEP 6: Create indexes for fast queries
# ===============================
print("Creating indexes...")
con.execute("CREATE INDEX IF NOT EXISTS idx_checklists ON checklists(sampling_event_id);")
con.execute("CREATE INDEX IF NOT EXISTS idx_observations_sampling ON observations(sampling_event_id);")
con.execute("CREATE INDEX IF NOT EXISTS idx_observations_species ON observations(species_id);")
print("Indexes created ✅")