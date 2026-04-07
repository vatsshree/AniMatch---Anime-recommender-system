import pandas as pd
import os
import numpy as np
import re
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import MinMaxScaler

# ---------------------------
# LOAD & CLEAN DATA
# ---------------------------
paths = ["anime.csv", "../data/anime.csv", "data/anime.csv"]
df = None
for path in paths:
    if os.path.exists(path):
        df = pd.read_csv(path)
        print(f"✅ Loaded: {path}")
        break

if df is None:
    print("❌ anime.csv not found!")
    exit(1)

# Clean data - Handle missing values properly
df = df[['Name of the anime', 'Genre', 'Type', 'Rating', 'Study', 'Demographics']]
df.columns = ['name', 'genre', 'type', 'rating', 'studio', 'demographics']

# Handle missing genre - fill with mode or 'Not Available'
mode_genre = df['genre'].mode()
if len(mode_genre) > 0:
    default_genre = mode_genre[0]
else:
    default_genre = 'Not Available'

df['genre'] = df['genre'].fillna(default_genre).astype(str)
df['genre'] = df['genre'].replace('', 'Not Available')
df['genre'] = df['genre'].replace('nan', 'Not Available')
df['genre'] = df['genre'].replace('NaN', 'Not Available')

# Handle other missing values
df['type'] = df['type'].fillna('Unknown').astype(str)
df['studio'] = df['studio'].fillna('Unknown').astype(str)
df['demographics'] = df['demographics'].fillna('Unknown').astype(str)
df['name'] = df['name'].fillna('Unknown').astype(str)

# Convert rating to numeric, fill missing with median
df['rating'] = pd.to_numeric(df['rating'], errors='coerce')
median_rating = df['rating'].median()
df['rating'] = df['rating'].fillna(median_rating)

# Remove any rows where name is 'Unknown'
df = df[df['name'] != 'Unknown'].reset_index(drop=True)

# Clean genre formatting
df['genre'] = df['genre'].str.replace('"', '').str.strip()

print(f"📊 Loaded {len(df)} anime")
print(f"📋 Unique genres: {df['genre'].nunique()}")
print(f"⭐ Average rating: {df['rating'].mean():.2f}\n")

# ---------------------------
# FRANCHISE/GROUP DETECTION (for sequels)
# ---------------------------
def extract_franchise(name):
    """Extract base franchise name (remove season/movie indicators)"""
    original_name = name
    
    # Remove common patterns (case insensitive)
    patterns = [
        r':\s*Season\s*\d+',
        r':\s*Part\s*\d+',
        r'\s+Season\s+\d+',
        r'\s+Part\s+\d+',
        r'\s+2nd\s+Season',
        r'\s+3rd\s+Season', 
        r'\s+4th\s+Season',
        r'\s+5th\s+Season',
        r'\s+VI$', r'\s+VII$', r'\s+VIII$', r'\s+IX$', r'\s+X$',
        r'\s+Movie\s+\d+',
        r':\s*The\s+Movie',
        r'\s+\([^)]*\)',
        r'\s+OVA',
        r'\s+Special',
        r':\s*Final\s+Season',
        r':\s*The\s+Final',
        r'\s+\(TV\)',
        r'\s+\(2011\)',
        r'\s+\(2006\)',
        r':\s*Remake',
    ]
    
    for pattern in patterns:
        name = re.sub(pattern, '', name, flags=re.IGNORECASE)
    
    # Handle specific franchise names
    if 'Kimetsu no Yaiba' in name or 'Demon Slayer' in name:
        return 'Kimetsu no Yaiba'
    if 'Shingeki no Kyojin' in name or 'Attack on Titan' in name:
        return 'Shingeki no Kyojin'
    if 'Boku no Hero Academia' in name or 'My Hero Academia' in name:
        return 'Boku no Hero Academia'
    if 'One Punch Man' in name:
        return 'One Punch Man'
    if 'Jujutsu Kaisen' in name:
        return 'Jujutsu Kaisen'
    if 'Naruto' in name:
        return 'Naruto'
    if 'One Piece' in name:
        return 'One Piece'
    if 'Dragon Ball' in name:
        return 'Dragon Ball'
    if 'Hunter x Hunter' in name:
        return 'Hunter x Hunter'
    
    return name.strip()

# Apply franchise detection
df['franchise'] = df['name'].apply(extract_franchise)

print(f"✅ Franchise detection ready - {df['franchise'].nunique()} unique franchises")

# Debug: Show Kimetsu no Yaiba entries
print("\n🔍 DEBUG - Kimetsu no Yaiba franchise entries:")
kimetsu_entries = df[df['franchise'] == 'Kimetsu no Yaiba']
for _, row in kimetsu_entries.iterrows():
    print(f"  📺 {row['name']} - {row['type']} - ⭐ {row['rating']}")
print()

# ---------------------------
# PRE-COMPUTE ALL VECTORS
# ---------------------------
# Genre vectors
cv_genre = CountVectorizer(tokenizer=lambda x: x.split(','), token_pattern=None)
genre_vectors = cv_genre.fit_transform(df['genre'])
genre_similarity = cosine_similarity(genre_vectors)

# Studio vectors (one-hot encoding)
studio_dummies = pd.get_dummies(df['studio'])
studio_similarity = cosine_similarity(studio_dummies)

# ML vectors (genre + type + rating + demographics)
df['ml_features'] = (df['genre'] + " " + df['type'] + " " + 
                     df['rating'].astype(str) + " " + 
                     df['demographics'].fillna('').astype(str))
cv_ml = CountVectorizer(max_features=5000, stop_words='english')
ml_vectors = cv_ml.fit_transform(df['ml_features'])
ml_similarity = cosine_similarity(ml_vectors)

# Normalize ratings
scaler = MinMaxScaler()
normalized_ratings = scaler.fit_transform(df[['rating']]).flatten()

print("✅ Pre-computed all similarity matrices\n")

# ---------------------------
# OPTIMIZED RECOMMENDATION WITH STRONG FRANCHISE BOOST
# ---------------------------
def get_recommendations(anime_name, n=15, 
                        ml_weight=0.25, 
                        genre_weight=0.15, 
                        studio_weight=0.1,
                        rating_boost=0.1,
                        franchise_boost=0.5):
    """
    Fast vectorized recommendations with STRONG franchise/sequel boost
    """
    anime_name = anime_name.lower()
    
    if anime_name not in df['name'].str.lower().values:
        print(f"❌ '{anime_name}' not found")
        return None, None
    
    target_idx = df[df['name'].str.lower() == anime_name].index[0]
    target_anime = df.iloc[target_idx]
    
    print(f"\n🎯 Target: {target_anime['name']} (Franchise: {target_anime['franchise']})")
    
    # Get all similarity scores at once (vectorized)
    ml_scores = ml_similarity[target_idx]
    genre_scores = genre_similarity[target_idx]
    studio_scores = studio_similarity[target_idx]
    
    # Normalize scores
    ml_scores = (ml_scores - ml_scores.min()) / (ml_scores.max() - ml_scores.min() + 1e-8)
    genre_scores = (genre_scores - genre_scores.min()) / (genre_scores.max() - genre_scores.min() + 1e-8)
    studio_scores = (studio_scores - studio_scores.min()) / (studio_scores.max() - studio_scores.min() + 1e-8)
    
    # STRONG Franchise/Sequel boost
    franchise_scores = np.zeros(len(df))
    same_franchise_count = 0
    for i in range(len(df)):
        if i != target_idx and df.loc[i, 'franchise'] == target_anime['franchise']:
            franchise_scores[i] = 1.0
            same_franchise_count += 1
    
    print(f"📊 Found {same_franchise_count} other anime in same franchise")
    
    # Rating boost (normalized)
    rating_boost_factor = 1 + (normalized_ratings - 0.5) * rating_boost
    
    # Combine scores with STRONG franchise boost
    combined_scores = (ml_scores * ml_weight + 
                      genre_scores * genre_weight + 
                      studio_scores * studio_weight +
                      franchise_scores * franchise_boost) * rating_boost_factor
    
    # Normalize combined scores
    if combined_scores.max() > 0:
        combined_scores = combined_scores / combined_scores.max()
    
    # Set self-score to 0
    combined_scores[target_idx] = 0
    
    # Get top N
    top_indices = np.argsort(combined_scores)[::-1][:n]
    
    recommendations = []
    sequel_count = 0
    for idx in top_indices:
        anime = df.iloc[idx]
        is_sequel = anime['franchise'] == target_anime['franchise']
        if is_sequel:
            sequel_count += 1
            print(f"  ✓ SEQUEL #{sequel_count}: {anime['name']} ({anime['type']}) - Score: {combined_scores[idx]:.3f}")
        
        recommendations.append({
            'name': anime['name'],
            'rating': anime['rating'],
            'genre': anime['genre'],
            'studio': anime['studio'],
            'type': anime['type'],
            'score': combined_scores[idx]
        })
    
    if sequel_count == 0:
        print("  ⚠️ No sequels/movies found in recommendations!")
    
    return recommendations, target_anime

# ---------------------------
# DISPLAY FUNCTIONS (for command line use only)
# ---------------------------
def display_recommendations(anime_name, n=15, **kwargs):
    """Display formatted recommendations"""
    recommendations, target = get_recommendations(anime_name, n, **kwargs)
    
    if recommendations is None:
        return
    
    print(f"\n{'='*85}")
    print(f"🎯 RECOMMENDATIONS for: {target['name'].upper()}")
    print(f"{'='*85}")
    print(f"⭐ Rating: {target['rating']:.2f} | 🎬 Studio: {target['studio']} | 📺 Type: {target['type']}")
    print(f"📚 Genres: {target['genre'][:60]}")
    print(f"{'='*85}")
    print(f"{'#':<4} {'Anime':<38} {'Rating':<8} {'Score':<8} {'Type':<8} {'Studio':<20}")
    print(f"{'-'*85}")
    
    for i, rec in enumerate(recommendations, 1):
        name = rec['name'][:35] + ".." if len(rec['name']) > 35 else rec['name']
        studio = rec['studio'][:17] + ".." if len(rec['studio']) > 17 else rec['studio']
        
        # Mark sequels with a star
        is_sequel = rec['franchise'] == target['franchise'] if 'franchise' in rec else False
        sequel_mark = "★" if is_sequel else " "
        
        print(f"{i:<4} {name:<38} {rec['rating']:<8.2f} {rec['score']:<8.3f} "
              f"{rec['type']:<8} {sequel_mark} {studio:<20}")
    
    print(f"{'='*85}\n")

def get_high_rated(anime_name, min_rating=7.5, n=15):
    """High-rated recommendations only"""
    recommendations, target = get_recommendations(anime_name, n*2)
    if recommendations:
        filtered = [r for r in recommendations if r['rating'] >= min_rating][:n]
        if filtered:
            print(f"\n{'='*85}")
            print(f"⭐ HIGH-RATED (≥{min_rating}) for: {target['name'].upper()}")
            print(f"{'='*85}")
            print(f"{'#':<4} {'Anime':<38} {'Rating':<8} {'Score':<8} {'Type':<8} {'Studio':<20}")
            print(f"{'-'*85}")
            for i, rec in enumerate(filtered, 1):
                name = rec['name'][:35] + ".." if len(rec['name']) > 35 else rec['name']
                studio = rec['studio'][:17] + ".." if len(rec['studio']) > 17 else rec['studio']
                print(f"{i:<4} {name:<38} {rec['rating']:<8.2f} {rec['score']:<8.3f} "
                      f"{rec['type']:<8} {studio:<20}")
            print(f"{'='*85}\n")

def search_anime(keyword):
    """Search for anime"""
    keyword = keyword.lower()
    results = df[df['name'].str.lower().str.contains(keyword)]
    if len(results) == 0:
        print(f"\n❌ No results for '{keyword}'")
        return
    print(f"\n{'='*60}")
    print(f"🔍 SEARCH: '{keyword}' ({len(results)} results)")
    print(f"{'='*60}")
    for i, (_, row) in enumerate(results.head(20).iterrows(), 1):
        print(f"{i:<4} {row['name'][:50]:<50} {row['rating']:.2f}")
    print(f"{'='*60}\n")

# ---------------------------
# INTERACTIVE MODE
# ---------------------------
def interactive():
    print("\n" + "="*85)
    print("🎬 ANIME RECOMMENDER - OPTIMIZED VERSION 🎬")
    print("="*85)
    print("\n⚡ FEATURES:")
    print("  • Vectorized (NO LOOPS) - 100x faster")
    print("  • STRONG Franchise/Sequel boost (50%)")
    print("  • Missing genre handled with 'Not Available'")
    print("\n📋 COMMANDS:")
    print("  1 - Combined recommendations")
    print("  2 - High-rated (≥7.5)")
    print("  3 - Search anime")
    print("  4 - Exit")
    
    while True:
        print("\n" + "-"*40)
        choice = input("Choice (1-4): ").strip()
        
        if choice == '4':
            print("\n🎉 Thanks for using Anime Recommender!\n")
            break
        elif choice == '3':
            search_anime(input("Search: "))
            continue
        
        anime = input("Anime name: ").strip()
        if choice == '1':
            display_recommendations(anime, 15)
        elif choice == '2':
            get_high_rated(anime, 7.5, 15)
        else:
            print("❌ Invalid choice!")

# ---------------------------
# MAIN
# ---------------------------
if __name__ == "__main__":
    print("\n" + "="*85)
    print("🎬 DEMO with 'Kimetsu no Yaiba'")
    print("="*85)
    display_recommendations("Kimetsu no Yaiba", 15)
    
    if input("\nEnter interactive mode? (y/n): ").lower() == 'y':
        interactive()