import pandas as pd
from extract import extract_data

def validate_data(df):
    print("=== Data Validation ===")
    
    print("\nMissing values:")
    print(df.isnull().sum())

    print("\nDuplicate order IDs:")
    print(df.duplicated(subset=["order_id"]).sum())

    print("\nInvalid quantity data type:")
    quantity_numeric = pd.to_numeric(
        df["quantity"],
        errors="coerce"
    )
    print(quantity_numeric.isnull().sum())

    print("\nInvalid quantity values:")
    print((quantity_numeric <= 0).sum())

    print("\nInvalid unit price:")
    print((df["unit_price"] <= 0).sum())
    
if __name__ == "__main__":
    df = extract_data("data/raw/orders.csv")
    validate_data(df)

    