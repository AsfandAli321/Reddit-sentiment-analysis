import os
import requests
from database import save_fetchlayer_posts, initialize_database
import datetime

def main():

    initialize_database()
    keyword = "AI"
    response = requests.post(
        "https://api.fetchlayer.dev/reddit/community-posts",
        json={
        "subreddit" : "developersPak",
        "sort": "new",
        "createdAfter": "2026-10-30",
        "limit": 200,
        "include" : ["body"]
    },
        headers={"Authorization": "Bearer ss-9e5cc2b6ead36e1f649db77d2c28bee1e5e41f9cdb31cdced97bb19afd91"},
    )
    data = response.json()

    print(data)
    print()
    print()
    print()

    if response.status_code == 200:
        posts =[]
        for post in data["items"]:
            post_db = {
                "post_id": post["fullname"],
                # "keyword": post.query, 
                "subreddit": post["subredditPrefixed"],
                "title": post["title"],
                "body": post["bodyText"],
                "url": post["url"],
                "published_at": post["createdAt"],
                "fetched_at": datetime.datetime.now().isoformat()
            }
            print("Title:", post["title"])
            print("body:", post["bodyText"])
            print("-" * 50)
            posts.append(post_db)
        # print(f" fetched {len(feed.entries)} posts live")
    save_fetchlayer_posts(posts)
    print(len(posts))

if __name__ == '__main__':
    main()