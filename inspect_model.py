
import joblib
import pandas as pd

# Load the saved Random Forest model
model = joblib.load("models/random_forest_original.joblib")

print("\n========== MODEL INFORMATION ==========")

print("Model type:", type(model))

# Inspect pipeline steps
if hasattr(model, "named_steps"):

    print("\nPipeline steps:")

    for name, step in model.named_steps.items():

        print(f"\nStep: {name}")
        print("Type:", type(step))

        if hasattr(step, "n_features_in_"):
            print("Number of input features:", step.n_features_in_)

        if hasattr(step, "feature_names_in_"):
            print("Expected feature names:")
            print(list(step.feature_names_in_))

# Inspect model-level feature information
if hasattr(model, "n_features_in_"):
    print("\nTotal model input features:", model.n_features_in_)

if hasattr(model, "feature_names_in_"):
    print("\nModel feature names:")
    print(list(model.feature_names_in_))


# Inspect the original feature dataset
df = pd.read_csv("data/processed/aircast_features.csv")

print("\n========== TRAINING DATASET ==========")

print("Dataset shape:", df.shape)

print("\nDataset columns:")
print(list(df.columns))

print("\nFirst five records:")
print(df.head())
