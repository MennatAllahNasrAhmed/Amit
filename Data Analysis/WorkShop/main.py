from Assignment.preprocessing import (
    Read_data_file,
    Drop_unnecessary_features,
    Check_data_type
)

from config.config import cols_to_drop


file_path = r"C:\Users\Techno Shield\OneDrive\Desktop\Data science course\Amit\Data Analysis\WorkShop\Titanic.csv"


# Read Dataset
df = Read_data_file(file_path)

if df is not None:

    print("Original Dataset:")
    print(df.head())

    # Show data type information
    print("\nData Type Report:")
    print(Check_data_type(df))

    # Remove unnecessary features
    df = Drop_unnecessary_features(df, cols_to_drop)

    print("\nDataset After Removing Unnecessary Features:")
    print(df.head())