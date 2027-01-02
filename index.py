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

subreddits = ['r/developersPak', 'r/PakistaniDevs']

# as_percent = st.sidebar.checkbox("Show as percentage", value=False)

df = load_sentiment_results(subreddits)
df = df.drop_duplicates(subset=["post_id"])
counts = (
    df.groupby(["sentiment_label"])
      .size()
      .reset_index(name="posts")
)
counts["percent"] = (
    counts["posts"] / counts["posts"].sum() * 100
)
print(counts)

fig = px.bar(
    counts,
    x="sentiment_label",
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
    labels={"posts": "number of posts" ,
            "keyword": "Keyword",
            "sentiment_label": "Sentiment"},
    # title=f'''Sentiment in Pakistani subreddits like <br> {", ".join(subreddit  for subreddit in subreddits)}''',
)
# fig.update_layout(barnorm="percent")

fig.update_traces(
    texttemplate="%{customdata[1]:.0f}%",   # on the bar: rounded percentage
    textposition="inside",
    hovertemplate="%{x}<br>%{customdata[0]} posts<extra>%{fullData.name}</extra>",  # hover: count
)
fig.update_yaxes(range=[0, counts.max()])
fig.update_layout(  height=720,
                    # title_xanchor="center",
                    # title_font=dict(size=30),
                    # title_x=0.5,
                    # title_y=0.95,
                    # margin=dict(t=100)
                    )
# st.plotly_chart(fig, width="stretch")

overview_summary = load_summary("overview")

st.markdown("""
<style>
@keyframes fadeIn {
    from { opacity: 0; }
    to   { opacity: 1; }
}
.st-key-overview_fade {
    animation: fadeIn 1s ease-in both;
}

@keyframes scrollFade {
    from { opacity: 0; transform: translateY(40px); }
    to   { opacity: 1; transform: translateY(0); }
}
@supports (animation-timeline: view()) {
    [class*="st-key-scroll_"] {
        animation: scrollFade linear both;
        animation-timeline: view();
        animation-range: entry 10% entry 90%;
    }
}

.ai-summary-label {
    display : inline-flex;
    align-items : center;
    justify-content : center;
    background-color : #e8e8e8;
    padding : 5px 10px;
    margin-bottom: 8px;
    border-radius : 5px; 
}
.ai-summary-label p {
    margin: 0;
    font-size: 14px;
}

p.fig-headings {
    font-size: 30px ;
    font-weight : bold;
    text-align : center;
}
</style>
""", unsafe_allow_html=True)

_, center_col, _ = st.columns([1, 2, 1])
with center_col:
    with st.container(key="overview_fade"):
        st.markdown(f"""
        <p class='fig-headings'>
        Sentiment in Pakistani subreddits like <br> {", ".join(subreddit  for subreddit in subreddits)}</p>""", unsafe_allow_html=True)
        st.plotly_chart(fig, width="stretch")
        st.markdown("""<div class='ai-summary-label'><p>AI Generated Summary</p> </div>""",unsafe_allow_html=True)
        st.markdown(f"""<p style='font-size:20px; text-align: justify; text-align-last: justify;'>{overview_summary}</p>""", unsafe_allow_html=True)
st.space("xxlarge")
#figure 2
comparison_df = load_sentiment_results()
comparison_df = comparison_df.drop_duplicates(subset=["post_id"])

print(comparison_df)
# comparison_df['subreddit'] = comparison_df['subreddit'].replace({'r/PakistaniDevs' : 'Pakistani subreddits' })
comparison_df.loc[comparison_df['subreddit'].isin(['r/developersPak', 'r/PakistaniDevs']), 'subreddit'] = 'Pakistani subreddits'

print(comparison_df)


comparison_df_counts = (
    comparison_df.groupby(["subreddit","sentiment_label"])
      .size()
      .reset_index(name="posts")
)
comparison_df_counts["percent"] = (
    comparison_df_counts["posts"] / comparison_df_counts.groupby("subreddit")["posts"].transform("sum") * 100
)
# print(comparison_df_counts)

fig2 = px.bar(
    comparison_df_counts,
    x="percent",
    y="subreddit",
    color="sentiment_label",
    barmode="stack",
    orientation='h',
    text_auto=",.0f",
    custom_data=["posts", "percent"],
    # barnorm="percent" if as_percent else None,
    category_orders={"sentiment_label": ["negative", "neutral", "positive"]},
    color_discrete_map={
        "negative": "#e74c3c",
        "neutral": "#95a5a6",
        "positive": "#2ecc71",
    },
    labels={
        "percent": "% of posts",
        "subreddit": "Subreddit",
        "sentiment_label": "Sentiment",
    }
)
# fig.update_layout(barnorm="percent")

fig2.update_traces(
    texttemplate="%{customdata[1]:.0f}%",   # on the bar: rounded percentage
    textposition="inside",
    hovertemplate="r/%{x}<br>%{customdata[0]} posts (%{customdata[1]:.1f}%)<extra>%{fullData.name}</extra>", # hover: count
)
fig2.update_xaxes(range=[0, 100], ticksuffix="%")   #
fig2.update_yaxes(autorange="reversed")    

comparison_summary = load_summary("comparison")  
with st.container(key="scroll_comparison"):
    st.write(""" <p class='fig-headings'>Comparison with other global subreddits</p>""", unsafe_allow_html=True)
    st.plotly_chart(fig2, width="stretch")
    st.markdown("""<div class='ai-summary-label'><p>AI Generated Summary</p> </div>""",unsafe_allow_html=True)
    st.markdown(f"<p style='font-size:20px; '>{comparison_summary}</p>", unsafe_allow_html=True)

st.space("xxlarge")
#figure 3
keyword_df = load_sentiment_results(subreddits)
#sorting the df by keywords with higher number of posts so that the selectbox shows them first.
keyword_options = (keyword_df.groupby(["keyword","sentiment_label"]).size().reset_index(name="posts"))
keywords = keyword_options.sort_values("posts", ascending=False)
keywords = keywords['keyword'].unique()

#displaying the selectbox on webpage
_, center_col, _ = st.columns([1, 2, 1])
with center_col:
    option = st.selectbox("View filtered sentimental analysis of Pakistani subreddits posts by keyword",keywords )

keyword_df = keyword_df[keyword_df["keyword"] == option]
keyword_df_counts = (
keyword_df.groupby(["sentiment_label"])
      .size()
      .reset_index(name="posts")
)
keyword_df_counts["percent"] = (
    keyword_df_counts["posts"] / keyword_df_counts["posts"].sum() * 100
)

fig3 = px.bar(
    keyword_df_counts,
    x="sentiment_label",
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
    labels={"posts": "number of posts" ,
            "keyword": "Keyword",
            "sentiment_label": "Sentiment"},
)
# fig.update_layout(barnorm="percent")

fig3.update_traces(
    texttemplate="%{customdata[1]:.0f}%",   # on the bar: rounded percentage
    textposition="inside",
    hovertemplate="%{x}<br>%{customdata[0]} posts<extra>%{fullData.name}</extra>",  # hover: count
)
fig3.update_layout(height=720)
fig3.update_xaxes(range=[0, keyword_df_counts.max()])

keyword_summary = load_summary("keyword", option)

with center_col:
    with st.container(key="scroll_keyword"):
        st.write(""" <p class='fig-headings'>Sentiment by Keywords</p>""", unsafe_allow_html=True)
        st.plotly_chart(fig3, width="stretch")
        st.markdown("""<div class='ai-summary-label'><p>AI Generated Summary</p> </div>""",unsafe_allow_html=True)
        st.markdown(f"<p style='font-size:20px; text-align: justify;'>{keyword_summary}</p>", unsafe_allow_html=True)