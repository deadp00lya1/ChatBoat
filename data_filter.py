import pandas as pd
import numpy as np

data_cache = None

def load_data(csv_path="BudgetAnalyzerSet_Expanded.csv"):
    global data_cache
    data_cache = pd.read_csv(csv_path)
    data_cache["Department"] = data_cache["Department"].str.strip()
    return data_cache

def filter_budget_data(query_input):
    global data_cache
    if data_cache is None:
        return {"error": "Data not loaded. Please call load_data() before filtering."}
    df = data_cache
    valid_columns = set(df.columns)
    filter_masks = []
    for key in ["Department", "Year"]:
        if key in query_input and key in valid_columns:
            value = query_input[key]
            if isinstance(value, list):
                filter_masks.append(df[key].isin(value))
            else:
                filter_masks.append(df[key] == value)
    if "Variance" in query_input and "Variance" in valid_columns:
        variance_value = query_input["Variance"]
        if isinstance(variance_value, dict):
            if "$lt" in variance_value:
                filter_masks.append(df["Variance"] < variance_value["$lt"])
            elif "$gt" in variance_value:
                filter_masks.append(df["Variance"] > variance_value["$gt"])
        elif isinstance(variance_value, (int, float)):
            filter_masks.append(df["Variance"] == variance_value)
    if filter_masks:
        combined_mask = np.logical_and.reduce(filter_masks)
    else:
        combined_mask = pd.Series([True] * len(df))
    columns_to_include = [col for col in ["Department", "Month", "Year"] if col in valid_columns]
    optional_columns = ["ActualExpenses", "ProjectedExpenses", "Variance", "Labels"]
    for col in optional_columns:
        if col == "Variance" and "Variance" in query_input and col in valid_columns:
            columns_to_include.append(col)
        elif query_input.get(col) and col in valid_columns:
            columns_to_include.append(col)
    columns_to_include = list(dict.fromkeys(columns_to_include))
    result_df = df.loc[combined_mask, columns_to_include]
    if result_df.empty:
       return {"Sorry, no records were found matching your filter criteria."} #TODO optimization of message
    return result_df.to_dict(orient="records")
