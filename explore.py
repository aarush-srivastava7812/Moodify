import pandas as pd
import os

def main():
    # Configure pandas to show all columns and width
    pd.set_option('display.max_columns', None)
    pd.set_option('display.width', 1000)

    # 1. Load the CSV with pandas
    csv_path = os.path.join('data', 'tracks_features.csv')
    print(f"Loading dataset from {csv_path}...")
    
    try:
        df = pd.read_csv(csv_path)
    except FileNotFoundError:
        print(f"Error: The file {csv_path} was not found. Please ensure it exists.")
        return
    except Exception as e:
        print(f"Error loading CSV: {e}")
        return

    # 2. Prints the column names and first 3 rows
    print("\n=== COLUMN NAMES ===")
    print(list(df.columns))
    
    print("\n=== FIRST 3 ROWS ===")
    print(df.head(3))
    
    # Target columns for statistics and null checks
    target_cols = ['valence', 'energy', 'danceability', 'tempo', 'loudness']
    
    # Filter columns to only those that exist in the dataframe to be safe
    existing_cols = [col for col in target_cols if col in df.columns]
    missing_cols = [col for col in target_cols if col not in df.columns]
    
    if missing_cols:
        print(f"\nWarning: The following target columns were not found in the dataset: {missing_cols}")
        
    if existing_cols:
        # 3. Prints min, max, and mean for these columns only
        print("\n=== SUMMARY STATISTICS (Min, Max, Mean) ===")
        summary = df[existing_cols].agg(['min', 'max', 'mean'])
        print(summary)
        
        # 4. Prints how many null values exist in each of those columns
        print("\n=== NULL VALUE COUNT ===")
        null_counts = df[existing_cols].isnull().sum()
        for col, count in null_counts.items():
            print(f"{col}: {count} null value(s)")
    else:
        print("\nError: None of the target columns exist in the loaded dataset.")

if __name__ == '__main__':
    main()
