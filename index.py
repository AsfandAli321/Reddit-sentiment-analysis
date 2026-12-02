import streamlit as st
import time

st.markdown('''# :red[Hello world]''')

# _reddit_mood_stream = "Mood of SWE across different subreddits in pakistan."
_reddit_mood_stream = st.markdown("Mood of SWE across different subreddits in pakistan.")

def stream_data():
    for word in _reddit_mood_stream.split(" "):
        yield word + " "
        time.sleep(0.09)


st.write_stream(stream_data, cursor='|')