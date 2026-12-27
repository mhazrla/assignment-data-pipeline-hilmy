import pandas as pd

RAW_PATH = "data/raw/automobileEDA_dirty_training.csv"

def load_data(path=RAW_PATH):
    return pd.read_csv(path)

def inspect_data(df):
    print("=== Lima baris pertama ===")
    print(df.head())
    print("\n=== Bentuk dataset ===")
    print(f"Baris: {df.shape[0]}, Kolom: {df.shape[1]}")
    print("\n=== Nama kolom ===")
    print(list(df.columns))
    print("\n=== Tipe data ===")
    print(df.dtypes)
    print("\n=== Missing values per kolom ===")
    print(df.isna().sum())
    print("\n=== Duplicate records ===")
    print(df.duplicated().sum())
    print("\n=== Nilai unik kolom kategorikal ===")
    for col in df.select_dtypes(include="object").columns:
        print(f"\n{col}: {df[col].nunique()} nilai unik")
        print(df[col].value_counts(dropna=False).head(10))

def clean_data(df):
    df = df.copy()
    before = len(df)
    missing_before = int(df.isna().sum().sum())

    df = df.drop_duplicates()
    dup_removed = before - len(df)

    text_cols = df.select_dtypes(include=["object", "str"]).columns
    for col in text_cols:
        df[col] = df[col].astype("string").str.strip().str.lower()

    # Parse to ISO date
    raw_dates = df["transaction_date"]
    parsed = pd.to_datetime(raw_dates, format="%Y-%m-%d", errors="coerce")
    mask = parsed.isna() & raw_dates.notna()
    parsed[mask] = pd.to_datetime(
        raw_dates[mask], format="mixed", dayfirst=True, errors="coerce"
    )
    df["transaction_date"] = parsed

    # Missing numeric -> median
    num_cols = df.select_dtypes(include="number").columns
    for col in num_cols:
        df[col] = df[col].fillna(df[col].median())

    # Missing categorical -> modus
    for col in text_cols:
        if col == "transaction_date":
            continue
        modus = df[col].mode(dropna=True)
        if len(modus):
            df[col] = df[col].fillna(modus[0])

    # Missing date -> modus
    df["transaction_date"] = df["transaction_date"].fillna(
        df["transaction_date"].mode()[0]
    )

    print(f"\nBaris sebelum: {before}, sesudah: {len(df)}")
    print(f"Duplikat dihapus: {dup_removed}")
    print(f"Missing sebelum: {missing_before}, sesudah: {int(df.isna().sum().sum())}")
    return df

def transform_data(df):
    df = df.copy()

    # Min-Max Scaling pada price
    pmin, pmax = df["price"].min(), df["price"].max()
    df["price_scaled"] = (df["price"] - pmin) / (pmax - pmin)

    # One-hot encoding aspiration
    df = pd.get_dummies(df, columns=["aspiration"], prefix="aspiration", dtype=int)

    # Ordinal encoding horsepower-binned
    order = {"low": 0, "medium": 1, "high": 2}
    df["horsepower-binned_encoded"] = df["horsepower-binned"].map(order)

    print(df[["price", "price_scaled"]].head())
    print(df[["horsepower-binned", "horsepower-binned_encoded"]].head())
    return df

PROCESSED_PATH = "data/processed/automobileEDA_processed.csv"

def save_data(df, path=PROCESSED_PATH):
    df.to_csv(path, index=False)
    print(f"\nTersimpan: {path} ({len(df)} baris, {len(df.columns)} kolom)")
    
if __name__ == "__main__":
    df = load_data()
    inspect_data(df)

    df_clean = clean_data(df)
    print(df_clean.head())

    df_transform = transform_data(df_clean)
    print(df_transform.head())

    save_data(df_transform)