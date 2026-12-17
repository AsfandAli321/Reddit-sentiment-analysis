import streamlit as st
import time
import plotly.express as px
from database import * 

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

#start
st.set_page_config(layout="wide")
custom_write_stream(stream=get_stream())


st.title("Sentiment across Pakistani subreddits")

subreddits = ['r/developersPak', 'r/PakistaniDevs']

# as_percent = st.sidebar.checkbox("Show as percentage", value=False)

df = load_sentiment_results(subreddits)

#keep this?
# as_percent = st.sidebar.checkbox("Show as percentage", value=False)

counts = (
    df.groupby(["keyword", "sentiment_label"])
      .size()
      .reset_index(name="posts")
)

counts["percent"] = (
    counts["posts"] / counts.groupby("keyword")["posts"].transform("sum") * 100
)
print(counts)

fig = px.bar(
    counts,
    x="keyword",
    y="posts",
    color="sentiment_label",
    barmode="stack",
    custom_data=["posts", "percent"],
    # barnorm="percent" if as_percent else None,
    category_orders={"sentiment_label": ["negative", "neutral", "positive"]},
    color_discrete_map={
        "negative": "#e74c3c",
        "neutral": "#95a5a6",
        "positive": "#2ecc71",
    },
    labels={"posts": "% of posts" ,
            "keyword": "Keyword",
            "sentiment_label": "Sentiment"},
    title=f"Sentiment by keyword in {subreddits}",
)
# fig.update_layout(barnorm="percent")

fig.update_traces(
    texttemplate="%{customdata[1]:.0f}%",   # on the bar: rounded percentage
    textposition="inside",
    hovertemplate="%{x}<br>%{customdata[0]} posts<extra>%{fullData.name}</extra>",  # hover: count
)
fig.update_yaxes(range=[0, counts.max()])

st.plotly_chart(fig, width="stretch")