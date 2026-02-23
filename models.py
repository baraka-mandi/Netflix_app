import json
import os

DATA_FILE = 'netflix.json'

def load_data():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, 'r', encoding='utf-8') as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=4)

def get_movie_by_title(title):
    data = load_data()
    for item in data:
        if str(item.get('title', '')).strip().lower() == title.strip().lower():
            return item
    return None

def filter_movies(limit=10, **kwargs):
    data = load_data()
    results = data
    
    # Dynamically filter by any provided schema attributes
    if 'type' in kwargs:
        results = [x for x in results if str(x.get('type', '')).lower() == kwargs['type'].lower()]
    if 'release_year' in kwargs:
        results = [x for x in results if x.get('release_year') == kwargs['release_year']]
    if 'age_certification' in kwargs:
        results = [x for x in results if str(x.get('age_certification', '')).lower() == kwargs['age_certification'].lower()]
    if 'runtime' in kwargs:
        results = [x for x in results if x.get('runtime') == kwargs['runtime']]
    if 'imdb_score' in kwargs:
        # Allow a slight margin or exact match for floats
        results = [x for x in results if x.get('imdb_score') == kwargs['imdb_score']]
    
    # Array matching (checks if requested genre/country exists in the movie's list)
    if 'genres' in kwargs and kwargs['genres']:
        search_genres = [g.lower() for g in kwargs['genres']]
        results = [x for x in results if any(g in [cg.lower() for cg in x.get('genres', [])] for g in search_genres)]
    
    if 'production_countries' in kwargs and kwargs['production_countries']:
        search_countries = [c.lower() for c in kwargs['production_countries']]
        results = [x for x in results if any(c in [cc.lower() for cc in x.get('production_countries', [])] for c in search_countries)]
        
    if limit and isinstance(limit, int):
        return results[:limit]
    return results

def add_entry(entry_data):
    data = load_data()
    data.append(entry_data)
    save_data(data)
    return entry_data

def update_entry(title, update_fields):
    data = load_data()
    for item in data:
        # Strict matching logic to prevent failure on updates
        if str(item.get('title', '')).strip().lower() == title.strip().lower():
            item.update(update_fields)
            save_data(data)
            return item
    return None

def delete_entry(title):
    data = load_data()
    initial_len = len(data)
    data = [x for x in data if str(x.get('title', '')).strip().lower() != title.strip().lower()]
    if len(data) < initial_len:
        save_data(data)
        return True
    return False