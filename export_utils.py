import io
import csv
import pandas as pd
from typing import Any, Tuple

def generate_csv_report(data: Any, file_name: str = "report.csv") -> Tuple[bytes, str]:
    """
    Generate a CSV report from a pandas DataFrame or a list of dicts.
    Returns (csv_bytes, file_name).
    """
    csv_buffer = io.StringIO()
    if hasattr(data, 'to_csv'):
        # Assume pandas DataFrame
        data.to_csv(csv_buffer, index=False)
    elif isinstance(data, list) and len(data) > 0 and isinstance(data[0], dict):
        writer = csv.DictWriter(csv_buffer, fieldnames=data[0].keys())
        writer.writeheader()
        writer.writerows(data)
    else:
        raise ValueError("Unsupported data format for CSV export.")
    csv_bytes = csv_buffer.getvalue().encode('utf-8')
    return csv_bytes, file_name

