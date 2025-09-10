import pandas as pd


class DataProcessor:
    @staticmethod
    def load_file(file):
        """Load CSV/XLS/XLSX into pandas DataFrame"""
        if file.filename.endswith(".csv"):
            return pd.read_csv(file)
        elif file.filename.endswith((".xlsx", ".xls")):
            return pd.read_excel(file)
        else:
            raise ValueError("Unsupported file format")

    @staticmethod
    def df_context(df, max_rows=5):
        """Return text summary + preview of dataframe"""
        if df is None:
            return "No dataset provided."

        shape = df.shape
        preview = df.head(max_rows).to_markdown(index=False)
        context = f"""
Dataset uploaded with {shape[0]} rows and {shape[1]} columns.
Here is a preview of the first {min(max_rows, shape[0])} rows:

{preview}
"""
        return context
