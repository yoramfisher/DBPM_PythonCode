import pandas as pd
import numpy as np

filename = r"txts\raster0.79.txt"

# 1. Load the data, skipping the 6 header/metadata lines
# Columns: x_position, y_position, A, B, C, D
df = pd.read_csv(
    filename,
    skiprows=6,
    sep=r'\s+',
    header=None,
    names=['x_pos', 'y_pos', 'A', 'B', 'C', 'D']
)

# Function to extract a slice matching a target coordinate with floating-point tolerance
def extract_slice(df, target_val, axis='y', tol=1e-4):
    col = 'y_pos' if axis == 'y' else 'x_pos'
    sort_col = 'x_pos' if axis == 'y' else 'y_pos'
    
    # Filter using np.isclose to handle floating-point precision differences
    mask = np.isclose(df[col], target_val, atol=tol)
    slice_df = df[mask].sort_values(by=sort_col).reset_index(drop=True)
    
    return slice_df

# ---------------------------------------------------------
# 2. Extract Row (e.g., Target y = 15.5902 mm)
# ---------------------------------------------------------
target_y = 15.5902
row_df = extract_slice(df, target_val=target_y, axis='y')

# Output row slice to CSV
row_filename = f"scan_row_y_{target_y}.csv"
row_df.to_csv(row_filename, sep=' ', index=False, header=False)
print(f"Extracted row (y={target_y}): {len(row_df)} points saved to {row_filename}")

# ---------------------------------------------------------
# 3. Extract Column (e.g., Target x = 11.5132 mm)
# ---------------------------------------------------------
target_x = 11.5132
col_df = extract_slice(df, target_val=target_x, axis='x')

# Output column slice to CSV
col_filename = f"scan_col_x_{target_x}.csv"
col_df.to_csv(col_filename, sep=' ', index=False, header=False)
print(f"Extracted column (x={target_x}): {len(col_df)} points saved to {col_filename}")