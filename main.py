from database import *
from sentiment import SentimentAnalyzer
import pandas as pd
def main():
    initialize_database()
    #enable after incoperating streamlit dashboard
    # posts = fetch_posts()

    # Load posts already collected and saved in SQLite.
    subreddits = ['r/cscareers','r/ExperiencedDevs']
    # posts = load_posts(subreddits)
    posts = load_fetchlayer_posts(subreddits)
    if posts.empty:
        print("No posts found. Run fetch_posts.py first.")
        return
    print(f"Fetched {len(posts)} posts.")

    print(f"Analyzing {len(posts)} posts...")

    if not posts.empty:
        analyzer = SentimentAnalyzer()
        # unique_posts = posts.sort_values("fetched_at", ascending=False).drop_duplicates("post_id")
        results = analyzer.analyze(posts)
        # Display the first 10 predictions.
        for result in results[:50]:
            print(
                f"{result['sentiment_label']} "
                f"({result['confidence']}) | "
                f"{result['title']} | "
                # f"{result['keyword']}" 
            )
        print(f"number of posts successfully analyzed: {len(results)}")
        save_sentiment_results(results)
    # 3. Save the collected posts to SQLite.
    # save_posts(posts)

    # print("Posts saved to the database.")




if __name__ == '__main__':
    main()