import streamlit as st
from database import *
st.title("Explore posts")

option = st.selectbox("Select subreddit", ['r/developersPak', 'r/PakistaniDevs'])
posts = load_posts([option])
sentiment_results = load_sentiment_results([option])
filtered_posts = posts[posts['post_id'].isin(sentiment_results['post_id'])]
print(posts)
print(sentiment_results)
print(f"filtered posts\n\n {'_'*100} {filtered_posts}")