import pandas as pd
import pickle
import os
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# Path to your actual Letterboxd file
csv_path = r'C:\Users\Maaz_PC\Desktop\ML sample\GUI\Letterbox Movie Classification Dataset.csv'

if not os.path.exists(csv_path):
    print(f"Error: Cannot find {csv_path}")
else:
    df = pd.read_csv(csv_path)
    
    # Mapping exact column names from your dataset
    X_cols = ['Runtime', 'Watches', 'Likes', 'Fans', 'Total_ratings']
    X = df[X_cols].fillna(0)
    y = [1 if x >= 3.5 else 0 for x in df['Average_rating'].fillna(0)]
    
    scaler = StandardScaler()
    scaled_X = scaler.fit_transform(X)
    
    model = RandomForestClassifier(n_estimators=100)
    model.fit(scaled_X, y)

    # Extracting dropdown data for the Search Bar
    data_to_save = {
        'model': model, 
        'scaler': scaler,
        'model_columns': X_cols,
        'genre_col_name': 'Genres',
        'lang_col_name': 'Original_language',
        'unique_genres': sorted(df['Genres'].dropna().unique().tolist()),
        'unique_languages': sorted(df['Original_language'].dropna().unique().tolist()),
        'unique_directors': sorted(df['Director'].dropna().unique().tolist()),
        'unique_descriptions': sorted(df['Description'].dropna().unique().tolist()),
    }

    with open('movie_model.pkl', 'wb') as f:
        pickle.dump(data_to_save, f)
    print("SUCCESS: movie_model.pkl created. Now copy this to your 'basics' folder.")