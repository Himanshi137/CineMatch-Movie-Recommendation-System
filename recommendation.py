
import pandas as pd
import ast
from pathlib import Path
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics.pairwise import cosine_similarity

BASE_DIR = Path(__file__).resolve().parent
DATA_PATH = BASE_DIR / "movies_metadata.csv"

# Load the larger movie dataset
movies = pd.read_csv(
    DATA_PATH,
    low_memory=False,
    on_bad_lines="skip"
)


# Keep the required movie columns
movies = movies[[
    "id",
    "title",
    "original_language",
    "genres",
    "overview",
    "poster_path",
    "release_date",
    "vote_average",
    "runtime"
]].copy()

movies.dropna(subset=["title"], inplace=True)
movies = movies.reset_index(drop=True)
movies["overview"] = movies["overview"].fillna("")
movies["original_language"] = movies["original_language"].fillna("")

def get_genres(value):
    try:
        data = ast.literal_eval(value)
        return " ".join(
            item["name"] for item in data
            if isinstance(item, dict) and "name" in item
        )
    except (ValueError, SyntaxError, TypeError):
        return ""

movies["genres"] = movies["genres"].apply(get_genres)

movies["tags"] = (
    movies["genres"] + " " + movies["overview"]
).str.lower()

movies.reset_index(drop=True, inplace=True)

# Convert movie descriptions into numerical vectors
vectorizer = CountVectorizer(
    max_features=5000,
    stop_words="english"
)

vectors = vectorizer.fit_transform(movies["tags"])


def recommend(movie_name, number=5):

    query = movie_name.strip()

    # First, search for an exact title
    matched = movies[
        movies["title"].str.lower() == query.lower()
    ]

    # If exact title is not found, search for a partial title
    if matched.empty:
        matched = movies[
            movies["title"].str.contains(
                query, case=False, na=False, regex=False
            )
        ]

    if matched.empty:
        print("Movie not found!")
        return []

    # Select the first matching movie
    movie_index = matched.index[0]
    selected_language = movies.loc[movie_index, "original_language"]

    # Calculate similarity
    similarity_scores = cosine_similarity(
        vectors[movie_index], vectors
    ).flatten()

    # Recommend movies in the same language
    candidates = movies[
        movies["original_language"] == selected_language
    ].index

    candidates = [i for i in candidates if i != movie_index]

    candidates = sorted(
        candidates,
        key=lambda i: similarity_scores[i],
        reverse=True
    )[:number]

    return movies.loc[candidates, "title"].tolist()


    matches = movies[
        movies["title"].str.lower().str.strip()
        == movie_name.strip().lower()
    ]

    if matches.empty:
        print("Movie not found. Please check the movie name.")
        return

    movie_index = matches.index[0]
    language = matches.iloc[0]["original_language"]

    similarity = cosine_similarity(
        vectors[movie_index], vectors
    ).flatten()

    # Prefer movies in the same language
    candidates = movies[
        movies["original_language"] == language
    ].index

    ranked = sorted(
        [(i, similarity[i]) for i in candidates if i != movie_index],
        key=lambda x: x[1],
        reverse=True
    )

    print("\nRecommended movies:\n")

    for index, score in ranked[:number]:
        print(movies.iloc[index]["title"])

if __name__ == "__main__":
    print("================================")
    print("    MOVIE RECOMMENDATION SYSTEM")
    print("================================")
    print("Total movies loaded:", len(movies))

    movie_name = input("\nEnter a movie name: ")
    recommend(movie_name)
if __name__ == "__main__":
    movie_name = input("Enter a movie name: ")

    results = recommend(movie_name, 5)

    print("\nRecommended Movies:")

    for movie in results:
        print(movie)