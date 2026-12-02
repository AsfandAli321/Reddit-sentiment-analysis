import streamlit as st
import time

# st.markdown('''# :red[Hello world]''')
# st.write(''' <h1>dasd</h1> ''', unsafe_allow_html=True)
_reddit_mood_stream = ''' # :blue[Mood of SWE across different subreddits in Pakistan.] '''

def stream_data():
    for word in _reddit_mood_stream.split(" "):
        yield word + " "
        time.sleep(0.09)


def custom_write_stream(stream):
    result = ""
    container = st.empty()
    for chunk in stream:
        result += chunk
        container.write(result, unsafe_allow_html=True)

def get_stream():
    for chunk in ''' <h1 style="color : #fc3d03; font-size : 80px;"> Mood of SWE across different subreddits in pakistan. </h1> ''':
        time.sleep(0.03)
        yield chunk


st.write_stream(stream_data, cursor='|')

custom_write_stream(stream=get_stream())