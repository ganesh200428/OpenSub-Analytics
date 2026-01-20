import os
from datetime import datetime

import pandas as pd


def export_to_excel(data, filename_prefix, output_dir):
    """Export a list of dicts or a DataFrame to an Excel file."""
    if isinstance(data, pd.DataFrame):
        df = data.copy()
    else:
        df = pd.DataFrame(data or [])

    os.makedirs(output_dir, exist_ok=True)
    timestamp = datetime.utcnow().strftime("%Y-%m-%d_%H-%M-%S")
    filename = f"{filename_prefix}_{timestamp}.xlsx"
    file_path = os.path.join(output_dir, filename)

    with pd.ExcelWriter(file_path, engine="xlsxwriter") as writer:
        df.to_excel(writer, index=False, sheet_name="data")
        worksheet = writer.sheets["data"]
        if not df.empty:
            for idx, col in enumerate(df.columns):
                series = df[col].astype(str).head(50)
                max_len = max([len(col)] + [len(val) for val in series])
                worksheet.set_column(idx, idx, min(max_len + 2, 60))

    return file_path
