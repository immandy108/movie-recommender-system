import streamlit as st
import pickle
import pandas as pd
import requests
import certifi
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

session = requests.Session()

retry = Retry(
    total=3,
    connect=3,
    backoff_factor=1,
    status_forcelist=[429, 500, 502, 503, 504],
    allowed_methods=["GET"]
)

session.mount("https://", HTTPAdapter(max_retries=retry))

movies_dict = pickle.load(open('movie_dict.pkl','rb'))
movies = pd.DataFrame(movies_dict)

st.title('Movie Recommender System')

selected_movie_name = st.selectbox(
    'Select Movie',
    movies['title'].values
)

similarity = pickle.load(open('similarity.pkl','rb'))

def fetch_poster(movie_id):
    try:
        response = session.get(
            f'https://api.themoviedb.org/3/movie/{movie_id}',
            params={'api_key': st.secrets['TMDB_API_KEY']},
            verify=certifi.where(),
            timeout=20
        )

        response.raise_for_status()
        data = response.json()

        poster_path = data.get('poster_path')

        if poster_path:
            return 'https://image.tmdb.org/t/p/w500/' + poster_path

        return None

    except requests.exceptions.RequestException as e:
        st.warning(f"Could not fetch poster for movie ID {movie_id}: {e}")
        return None

    
def recommend(movie):
    movie_index = movies[movies['title'] == movie].index[0]
    distances = similarity[movie_index]
    movie_list = sorted(list(enumerate(distances)),reverse = True, key = lambda x:x[1])[1:11]

    recommend_movies = []
    recommended_movies_posters = []
    for i in movie_list:
        movie_id = movies.iloc[i[0]]['movie_id']

        recommend_movies.append(movies.iloc[i[0]].title)
        # Fetch Poster From API
        recommended_movies_posters.append(fetch_poster(movie_id))

    return recommend_movies, recommended_movies_posters

if st.button('Recommend'):
    names,posters = recommend(selected_movie_name)
    
    for i in range(0, 10, 5):
        cols = st.columns(5)

        for j in range(5):
            with cols[j]:
                st.write(names[i + j])
                st.image(posters[i + j])