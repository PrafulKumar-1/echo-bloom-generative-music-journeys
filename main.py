import numpy as np
import pandas as pd
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.preprocessing import StandardScaler
import random

class EchoBloom:
    def __init__(self, decay_rate=0.01, exploration_rate=0.1):
        self.user_profile = {}
        self.song_data = None
        self.decay_rate = decay_rate
        self.exploration_rate = exploration_rate

    def load_song_data(self, data):
        self.song_data = pd.DataFrame(data)
        self.song_data.set_index('song_id', inplace=True)

    def initialize_user_profile(self, user_id):
        self.user_profile[user_id] = {
            'liked_songs': [],
            'disliked_songs': [],
            'genre_preferences': {}
        }

    def update_user_profile(self, user_id, song_id, like=True):
        if user_id not in self.user_profile:
            self.initialize_user_profile(user_id)

        song_genres = self.song_data.loc[song_id, 'genre'].split(',')
        for genre in song_genres:
            genre = genre.strip()
            if genre not in self.user_profile[user_id]['genre_preferences']:
                self.user_profile[user_id]['genre_preferences'][genre] = 0.0

            if like:
                self.user_profile[user_id]['genre_preferences'][genre] += 1.0
            else:
                self.user_profile[user_id]['genre_preferences'][genre] -= 0.5

        if like:
            self.user_profile[user_id]['liked_songs'].append(song_id)
        else:
            self.user_profile[user_id]['disliked_songs'].append(song_id)

        self.decay_genre_preferences(user_id)

    def decay_genre_preferences(self, user_id):
        for genre in self.user_profile[user_id]['genre_preferences']:
            self.user_profile[user_id]['genre_preferences'][genre] *= (1 - self.decay_rate)

    def recommend_songs(self, user_id, num_recommendations=5):
        if user_id not in self.user_profile:
            self.initialize_user_profile(user_id)

        eligible_songs = self.song_data.index.difference(
            self.user_profile[user_id]['liked_songs'] + self.user_profile[user_id]['disliked_songs']
        )

        if not eligible_songs.any():
            return random.sample(list(self.song_data.index), min(num_recommendations, len(self.song_data)))

        genre_scores = {}
        for song_id in eligible_songs:
            genre_scores[song_id] = 0.0
            song_genres = self.song_data.loc[song_id, 'genre'].split(',')
            for genre in song_genres:
                genre = genre.strip()
                if genre in self.user_profile[user_id]['genre_preferences']:
                    genre_scores[song_id] += self.user_profile[user_id]['genre_preferences'][genre]

        # Exploration: Randomly select some songs
        num_explore = int(num_recommendations * self.exploration_rate)
        explore_songs = random.sample(list(eligible_songs), min(num_explore, len(eligible_songs)))

        # Exploitation: Select songs based on genre scores
        exploit_songs = sorted(genre_scores, key=genre_scores.get, reverse=True)[:num_recommendations - num_explore]

        recommendations = explore_songs + exploit_songs
        return recommendations[:num_recommendations]

# Example Usage
if __name__ == '__main__':
    # Synthetic Song Data
    song_data = {
        'song_id': [1, 2, 3, 4, 5, 6, 7, 8, 9, 10],
        'title': ['Song A', 'Song B', 'Song C', 'Song D', 'Song E', 'Song F', 'Song G', 'Song H', 'Song I', 'Song J'],
        'artist': ['Artist X', 'Artist Y', 'Artist Z', 'Artist X', 'Artist Y', 'Artist Z', 'Artist X', 'Artist Y', 'Artist Z', 'Artist X'],
        'genre': ['Pop', 'Rock', 'Hip Hop', 'Pop', 'Rock', 'Hip Hop', 'Pop, Electronic', 'Rock, Alternative', 'Hip Hop', 'Pop']
    }

    # Initialize EchoBloom
    echo_bloom = EchoBloom()
    echo_bloom.load_song_data(song_data)

    # Simulate User Interaction
    user_id = 'user123'
    echo_bloom.update_user_profile(user_id, 1, like=True)  # User likes Song A (Pop)
    echo_bloom.update_user_profile(user_id, 2, like=False) # User dislikes Song B (Rock)
    echo_bloom.update_user_profile(user_id, 4, like=True)  # User likes Song D (Pop)

    # Get Recommendations
    recommendations = echo_bloom.recommend_songs(user_id, num_recommendations=5)
    print(f"Recommended songs for {user_id}: {recommendations}")
    print(f"User Profile: {echo_bloom.user_profile}")