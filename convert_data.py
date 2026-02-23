import pandas as pd
import json
import ast

def clean_list(list_str):
    try:
        # Converts string representation of list "['a', 'b']" to actual list ['a', 'b']
        return ast.literal_eval(list_str)
    except:
        return []

def convert_csv_to_json(csv_path, json_path):
    df = pd.read_csv(csv_path)
    
    # Handle missing values
    df['description'] = df['description'].fillna("")
    df['age_certification'] = df['age_certification'].fillna("NR")
    df['imdb_score'] = df['imdb_score'].fillna(0.0)
    
    # Convert stringified lists to actual lists
    df['genres'] = df['genres'].apply(clean_list)
    df['production_countries'] = df['production_countries'].apply(clean_list)
    
    # Convert to list of dicts
    data = df.to_dict(orient='records')
    
    with open(json_path, 'w') as f:
        json.dump(data, f, indent=4)
    print(f"Successfully converted {csv_path} to {json_path}")

if __name__ == "__main__":
    convert_csv_to_json('Netflix.csv', 'netflix.json')