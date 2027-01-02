
import pandas as pd

print("\n========== AIRCAST FEATURE REVIEW ==========")

# Load cleaned dataset
df = pd.read_csv("data/processed/plammoodu_cleaned.csv")

# Display dataset dimensions
print("\n1. DATASET SHAPE")
print(df.shape)

# Display all columns and their data types
print("\n2. COLUMN NAMES AND DATA TYPES")
print(df.dtypes)

# Display first five records
print("\n3. FIRST FIVE RECORDS")
print(df.head())

# Display date range
print("\n4. DATE RANGE")
print("Start:", df["date"].min())
print("End:", df["date"].max())

print("\n========== FEATURE REVIEW COMPLETE ==========")
