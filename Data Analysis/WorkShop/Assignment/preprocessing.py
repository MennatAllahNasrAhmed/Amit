import pandas as pd


def Read_data_file(file_path):
    try:
        return pd.read_csv(file_path)

    except FileNotFoundError:
        print("Error: The file was not found.")

    except PermissionError:
        print("Error: You do not have permission to read this file.")

    except Exception as e:
        print(f"Error: Unable to read the file. {e}")


def Drop_unnecessary_features(df, cols_to_drop):
    return df.drop(columns=cols_to_drop)


def Check_data_type(df):
    report = pd.DataFrame({
        "Column Name": df.columns,
        "Data Type": df.dtypes.astype(str),
        "Unique Values": df.nunique()
    })

    return report.T