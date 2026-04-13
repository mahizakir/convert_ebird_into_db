import pandas as pd
import gzip
from itertools import islice

FILE = "ebd_relJan-2026.txt.gz"

print("\n=== STEP 1: Show first 10 raw lines ===\n")

with gzip.open(FILE, "rt") as f:
    for line in islice(f, 10):
        print(line.strip())


print("\n=== STEP 2: Load a small sample with pandas ===\n")

# Only load a tiny portion
df = pd.read_csv(
    FILE,
    sep="\t",
    compression="gzip",
    nrows=5000,      # smaller sample because file is massive
    low_memory=False
)

print("Sample shape:", df.shape)


print("\n=== STEP 3: Column names ===\n")

for col in df.columns:
    print(col)


print("\n=== STEP 4: Data types ===\n")
print(df.dtypes)


print("\n=== STEP 5: First 5 rows ===\n")
print(df.head())


print("\n=== STEP 6: Basic statistics (sample only) ===\n")
print(df.describe(include="all"))


print("\n=== STEP 7: Missing values (sample only) ===\n")
print(df.isna().sum())


print("\n=== STEP 8: Unique values for important columns ===\n")

important_cols = [
    "COMMON NAME",
    "SCIENTIFIC NAME",
    "COUNTRY",
    "STATE",
    "OBSERVATION DATE",
    "SAMPLING EVENT IDENTIFIER"
]

for col in important_cols:
    if col in df.columns:
        print(f"\nTop 10 values in {col}:")
        print(df[col].value_counts().head(10))


print("\n=== STEP 9: Example row structure ===\n")
print(df.iloc[0].to_dict())