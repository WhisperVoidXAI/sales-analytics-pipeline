import pandas as pd


def load_data(file_path):
    """
    Load dataset from CSV file
    """
    return pd.read_csv(file_path)


def clean_data(df):
    """
    Clean and prepare dataset
    """

    # Remove duplicate rows
    df = df.drop_duplicates()

    # Convert dates
    df["Order Date"] = pd.to_datetime(df["Order Date"])
    df["Ship Date"] = pd.to_datetime(df["Ship Date"])

    # Fill missing postal codes if any
    df["Postal Code"] = df["Postal Code"].fillna(0)

    return df


def dataset_info(df):
    """
    Print dataset summary
    """

    print("\nDataset Shape:")
    print(df.shape)

    print("\nMissing Values:")
    print(df.isnull().sum())

    print("\nDuplicate Rows:")
    print(df.duplicated().sum())