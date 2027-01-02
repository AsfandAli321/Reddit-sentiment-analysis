import streamlit as st

pages =[
        st.Page("index.py", title="Home"),
        st.Page("posts_page.py", title="Explore posts"),
    ]

pg = st.navigation(pages)
pg.run()