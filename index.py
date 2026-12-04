import streamlit as st
import time

# st.markdown('''# :red[Hello world]''')
# st.write(''' <h1>dasd</h1> ''', unsafe_allow_html=True)
_reddit_mood_stream = ''' # :blue[Mood of SWE across different subreddits in Pakistan.] '''



def custom_write_stream(stream):
    result = ""
    container = st.empty()
    for chunk in stream:
        result += chunk
        container.write(result + "|", unsafe_allow_html=True)
    #the cursor was appearing below the text as well so adding this line at the end removed it.
    container.write(result,unsafe_allow_html=True)

def get_stream():
    for chunk in ''' <h1 style="color : #fc3d03; font-size : 120px;"> Mood of Developers across different subreddits in Pakistan. </h1> ''':
        yield chunk
        time.sleep(0.03)


st.set_page_config(layout="wide")
custom_write_stream(stream=get_stream())